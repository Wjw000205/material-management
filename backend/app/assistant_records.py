from fastapi import HTTPException
from sqlalchemy import select, update

from .business import (
    SCAN_KINDS, check_resource, conflict, create_object, object_for, operation_record, project_of, scope, update_project,
)
from .business_models import Batch, Project, ProjectUpdate, Review, Task
from .repository import audit, drafts, new_id, now, row_for


def save_run(conn, user, module_key, instruction, result, *, target=None, versions=None):
    run_id = new_id("run")
    project_id = project_of(target) if target else None
    persisted = []
    for spec in result.get("drafts", []):
        draft_id = new_id("draft")
        draft = {
            "draft_id": draft_id, "run_id": run_id, "module_key": module_key,
            "type": spec["type"], "title": spec["title"], "status": "pending",
            "payload": spec["payload"], "project_id": project_id,
            "target_id": target["id"] if target else None, "target_version": target["version"] if target else None,
            "created_by": user["username"], "created_at": now(),
            "input_versions": versions or [],
        }
        conn.execute(drafts.insert().values(id=draft_id, owner=user["username"],
                                            project_id=project_id, status="pending", data=draft))
        persisted.append(draft)
    cross_project = len({ref["project_id"] for ref in versions or []}) > 1
    stored_result = {key: value for key, value in result.items() if key not in {"data", "answer"}} if cross_project else result
    audit(conn, "assistant_run", user["username"], {
        "run_id": run_id, "instruction": instruction, "intent": result.get("intent", result.get("tool")),
        "mode": result.get("mode", "deterministic"), "model": result.get("model"),
        "rules_version": "rd-analysis-v1", "error": result.get("error"), "target_id": target["id"] if target else None,
        "target_version": target["version"] if target else None, "input_versions": versions or [],
        "result": stored_result,
    }, project_id=None if cross_project else project_id,
        object_id=None if cross_project or not target else target["id"], module_key=module_key, event_id=run_id)
    return {**result, "run_id": run_id, "drafts": persisted}


def list_drafts(conn, user, limit, offset, status=None):
    statement = select(drafts.c.data).where(scope(conn, user, drafts))
    if status:
        statement = statement.where(drafts.c.status == status)
    return list(conn.execute(statement.order_by(drafts.c.id).limit(limit).offset(offset)).scalars())


def transition(conn, user, draft_id, status, *, demo=False):
    row = row_for(conn, drafts, draft_id, lock=True)
    check_resource(conn, user, row, write=True)
    draft = row["data"]
    if row["status"] == status:
        return draft
    if row["status"] != "pending" or row["owner"] == "__legacy__":
        raise conflict("草稿当前状态不允许此操作")
    updated = {**draft, "status": status, "updated_at": now()}
    event_project = row["project_id"]
    if status == "confirmed":
        target = None
        if draft.get("target_id"):
            target = object_for(conn, user, draft["target_id"], kinds=SCAN_KINDS, write=True, lock=True)
            if target["version"] != draft["target_version"]:
                raise conflict("目标对象版本已变化，请重新生成草稿")
        for version in draft.get("input_versions", []):
            bound = object_for(conn, user, version["id"], kinds=SCAN_KINDS, lock=True)
            if bound["version"] != version["version"]:
                raise conflict("分析输入版本已变化，请重新生成草稿")
        payload = draft["payload"]
        module = payload.get("writeback_target") or draft["module_key"]
        command = None
        if demo:
            result = operation_record(conn, user, module, draft["type"], payload, ai_generated=True, target=target)
        else:
            if draft["type"] == "form_fill" and not target:
                fields = payload["fields"]
                command = Project(kind="project", name=fields["project_name"],
                                  family=fields["material_family"],
                                  description="、".join(fields["target_properties"]))
            elif target and draft["type"] == "task":
                command = Task(kind="task", name=draft["title"], parent_id=project_of(target),
                               assignee=user["username"], description=payload["description"])
            elif target and draft["type"] == "batch":
                command = Batch(kind="batch", name=draft["title"], parent_id=target["id"],
                                produced_on=payload["produced_on"], description=payload["description"])
            elif target and draft["type"] == "review":
                command = Review(kind="review", name=draft["title"], parent_id=target["id"],
                                 stage=payload["stage"], description=payload["description"])
            elif target:
                command = {"kind": "analysis", "parent_id": target["id"], "name": draft["title"],
                           "analysis": payload, "source_run_id": draft["run_id"]}
            else:
                raise HTTPException(422, "当前草稿缺少可写回的研发对象")
            if draft["type"] == "update_project":
                entity = update_project(conn, user, target["id"], ProjectUpdate.model_validate(payload["project_update"]))
            else:
                entity = create_object(conn, user, command, module_key=module)
            result = operation_record(conn, user, module, draft["type"], payload,
                                      ai_generated=True, target=target, result=entity)
            event_project = project_of(entity)
        updated["application"] = result
    conn.execute(update(drafts).where(drafts.c.id == draft_id).values(status=status, data=updated))
    audit(conn, f"draft_{status}", user["username"], updated,
          project_id=event_project,
          object_id=updated.get("application", {}).get("object_id"), module_key=draft["module_key"])
    return updated
