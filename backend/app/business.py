from __future__ import annotations

from collections import Counter
from itertools import product
import operator
import re
from typing import Any

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import delete, or_, select, update

from .business_models import (
    STAGES, STAGE_REQUIREMENTS, Batch, Constraint, ExperimentPlan, ProjectMember, ReviewDecision, RiskUpdate,
    Sample, TaskUpdate,
)
from .repository import accounts, audit, events, members, migrations, new_id, now, objects, row_for, uploads

SCAN_KINDS = {"project", "material", "formula", "batch", "sample", "test", "characterization"}
PARENT_KINDS = {
    "material": {"project"}, "formula": {"material"}, "batch": {"formula"},
    "sample": {"batch"}, "test": {"sample"}, "characterization": {"sample"},
    "task": {"project"}, "risk": SCAN_KINDS, "deviation": SCAN_KINDS, "review": SCAN_KINDS,
    "risk_assessment": SCAN_KINDS, "evidence_link": SCAN_KINDS, "experiment_plan": {"formula"}, "analysis": SCAN_KINDS,
}
OPS = {"le": operator.le, "ge": operator.ge, "eq": operator.eq}


def missing():
    return HTTPException(404, "资源不存在或当前账户无权访问")


def conflict(message):
    return HTTPException(409, message)


def project_of(row):
    return row["id"] if row["kind"] == "project" else row["project_id"]


def project_ids(conn, user):
    return set(conn.execute(select(members.c.project_id).where(
        members.c.username == user["username"],
    )).scalars())


def scope(conn, user, table):
    if user["role"] == "admin":
        return True
    if table is objects:
        allowed = project_ids(conn, user)
        return or_(table.c.project_id.in_(allowed), table.c.id.in_(allowed))
    owner = table.c.actor if table is events else table.c.owner
    return or_(table.c.project_id.in_(project_ids(conn, user)),
               (table.c.project_id.is_(None) & (owner == user["username"])))


def check_project(conn, user, project_id, *, write=False):
    if user["role"] == "admin":
        return
    role = conn.execute(select(members.c.role).where(
        members.c.username == user["username"], members.c.project_id == project_id,
    )).scalar_one_or_none()
    if role is None:
        raise missing()
    if write and (role != "editor" or user["role"] == "viewer"):
        raise HTTPException(403, "当前账户对该项目只有查看权限")


def object_for(conn, user, object_id, *, kinds=None, write=False, lock=False):
    row = row_for(conn, objects, object_id, lock=lock)
    if not row or (kinds is not None and row["kind"] not in kinds):
        raise missing()
    check_project(conn, user, project_of(row), write=write)
    return row


def check_resource(conn, user, row, *, write=False):
    if not row:
        raise missing()
    if row["project_id"]:
        check_project(conn, user, row["project_id"], write=write)
    elif user["role"] != "admin" and row["owner"] != user["username"]:
        raise missing()
    if write and user["role"] == "viewer":
        raise HTTPException(403, "当前账户只有查看权限")


def _validate_assignee(conn, project_id, username):
    user = conn.execute(select(accounts).where(accounts.c.username == username)).mappings().first()
    membership = conn.execute(select(members.c.role).where(
        members.c.project_id == project_id, members.c.username == username,
    )).scalar_one_or_none()
    if user is None or (user["role"] != "admin" and (membership != "editor" or user["role"] == "viewer")):
        raise HTTPException(422, "负责人必须是具备项目编辑权限的账户")


def create_object(conn, user, payload, *, module_key=None):
    data = payload if isinstance(payload, dict) else payload.model_dump(mode="json")
    kind = data["kind"]
    if user["role"] == "viewer":
        raise HTTPException(403, "当前账户只有查看权限")

    from .workflow_services import EXTRA_PARENTS, prepare

    parent_id = data.get("parent_id")
    project_id = None
    if kind != "project":
        parent = object_for(conn, user, parent_id, kinds=PARENT_KINDS.get(kind) or EXTRA_PARENTS[kind], write=True, lock=True)
        project_id = project_of(parent)
    if kind == "formula":
        siblings = conn.execute(select(objects.c.data).where(
            objects.c.parent_id == parent_id, objects.c.kind == "formula",
        )).scalars()
        if any(item["recipe"] == data["recipe"] and item["revision"] == data["revision"] for item in siblings):
            raise conflict("该配方版本已存在")
    elif kind in {"risk", "deviation"}:
        data = {**data, "status": "open", "review_status": "pending"}
    elif kind == "task":
        _validate_assignee(conn, project_id, data["assignee"])
        data = {**data, "status": "open"}
    elif kind == "review":
        project = row_for(conn, objects, project_id, lock=True)
        if project["data"]["stage"] != data["stage"]:
            raise conflict("评审阶段与当前项目阶段不一致")
        data = {**data, "approval": "pending",
                "target_version": parent["version"], "project_version": project["version"]}
    elif kind == "evidence_link":
        target = object_for(conn, user, data["target_id"], kinds={"test", "characterization"})
        if target["project_id"] != project_id or target["id"] == parent_id:
            raise HTTPException(422, "证据必须属于同一项目并且引用其他对象")
        data = {**data, "target_version": target["version"], "parent_version": parent["version"],
                "purpose": "reference"}
    elif kind == "characterization" and data.get("source_file_id"):
        file = row_for(conn, uploads, data["source_file_id"], lock=True)
        check_resource(conn, user, file, write=True)
        if file["project_id"] != project_id or file["data"].get("sample_id") != parent_id:
            raise HTTPException(422, "原文件须绑定到当前样品")
    if kind in EXTRA_PARENTS:
        data = prepare(conn, user, parent, data)
    if kind == "experiment_plan":
        data, combinations = experiment_combinations(data)
    timestamp = now()
    row = {
        "id": new_id(kind), "kind": kind, "project_id": project_id, "parent_id": parent_id,
        "owner": user["username"], "name": data["name"], "version": 1,
        "created_at": timestamp, "updated_at": timestamp, "data": data,
    }
    conn.execute(objects.insert().values(**row))
    if kind == "project":
        conn.execute(members.insert().values(project_id=row["id"], username=user["username"], role="editor"))
    elif kind == "experiment_plan":
        links = []
        for index, factors in enumerate(combinations, start=1):
            batch_name = f"{row['id']}-{index:03d}"
            batch = create_object(conn, user, Batch(kind="batch", name=batch_name, parent_id=parent_id,
                                                   produced_on=data["date"]))
            sample = create_object(conn, user, Sample(kind="sample", name=f"{batch_name}-S01",
                                                       parent_id=batch["id"]))
            links.append({"factors": factors, "batch_id": batch["id"], "sample_id": sample["id"]})
        row["data"] = {**data, "combinations": links}
        conn.execute(update(objects).where(objects.c.id == row["id"]).values(data=row["data"]))
    audit(conn, "create", user["username"], {"kind": kind, "name": row["name"], "version": 1},
          project_id=project_of(row), object_id=row["id"], module_key=module_key)
    return row


def experiment_combinations(data):
    factors = {factor["name"]: factor for factor in data["factors"]}
    if len(factors) != len(data["factors"]):
        raise HTTPException(422, "实验因子名称重复")
    constraints = [*data["constraints"]]
    pattern = re.compile(r"(.+?)\s*(<=|>=|=|≤|≥|＝)\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*(.+)")
    operators = {"<=": "le", "≤": "le", ">=": "ge", "≥": "ge", "=": "eq", "＝": "eq"}
    for clause in filter(None, map(str.strip, re.split(r"[、，,；;\n]+", data.get("constraints_text", "")))):
        match = pattern.fullmatch(clause)
        if not match:
            raise HTTPException(422, f"约束需要包含因子、运算符、数值和单位：{clause}")
        factor, comparison, number, unit = match.groups()
        try:
            constraints.append(Constraint(factor=factor, operator=operators[comparison],
                                          value=float(number), unit=unit).model_dump())
        except ValidationError as error:
            raise HTTPException(422, f"约束数值或单位无效：{clause}") from error
    if len(constraints) > 20:
        raise HTTPException(422, "约束总数不能超过20项")
    for constraint in constraints:
        factor = factors.get(constraint["factor"])
        if not factor or factor["unit"] != constraint["unit"]:
            raise HTTPException(422, f"约束因子或单位不匹配：{constraint['factor']}")
    levels = {
        name: sorted({level for level in factor["levels"] if all(
            OPS[rule["operator"]](level, rule["value"]) for rule in constraints if rule["factor"] == name
        )}) for name, factor in factors.items()
    }
    blocked = [name for name, values in levels.items() if not values]
    if blocked:
        raise HTTPException(422, "以下因子没有满足约束的水平：" + "、".join(blocked))
    total = 1
    for values in levels.values():
        total *= len(values)
    if total > 200:
        raise HTTPException(422, "满足约束的组合超过200组，请缩小因子范围")
    return {**data, "constraints": constraints, "rule_version": "cartesian-filter-v1"}, [
        dict(zip(levels, combo)) for combo in product(*levels.values())
    ]


def list_objects(conn, user, *, kind=None, kinds=None, project_id=None, parent_id=None,
                 limit=None, offset=0, options_only=False):
    columns = (objects.c.id, objects.c.kind, objects.c.name, objects.c.version) if options_only else (objects,)
    statement = select(*columns).where(scope(conn, user, objects)).order_by(objects.c.created_at, objects.c.id)
    if kinds is not None:
        statement = statement.where(objects.c.kind.in_(kinds))
    if kind:
        statement = statement.where(objects.c.kind == kind)
    if project_id:
        check_project(conn, user, project_id)
        statement = statement.where(or_(objects.c.project_id == project_id, objects.c.id == project_id))
    if parent_id:
        object_for(conn, user, parent_id)
        statement = statement.where(objects.c.parent_id == parent_id)
    if limit is not None:
        statement = statement.limit(limit).offset(offset)
    return [dict(row) for row in conn.execute(statement).mappings()]


def related_objects(conn, user, selected):
    project_id = project_of(selected)
    records = list_objects(conn, user, project_id=project_id)
    by_id = {record["id"]: record for record in records}
    children = {}
    for record in records:
        children.setdefault(record["parent_id"], []).append(record)
    ancestors = [selected]
    parent_id = selected["parent_id"]
    while parent_id:
        parent = by_id[parent_id]
        ancestors.append(parent)
        parent_id = parent["parent_id"]
    descendants = []
    queue = [selected["id"]]
    for record_id in queue:
        for child in children.get(record_id, []):
            descendants.append(child)
            queue.append(child["id"])
    return [*ancestors, *descendants]


def stage_assessment(conn, user, selected, stage):
    records = related_objects(conn, user, selected)
    labels = Counter(row["kind"] for row in records)
    project = next(row for row in records if row["kind"] == "project")
    missing_kinds = [kind for kind in STAGE_REQUIREMENTS[stage] if not labels[kind]]
    evidence = [row for row in records if row["kind"] in {"test", "characterization"}]
    files = {row["id"]: row for row in conn.execute(select(
        uploads.c.id, uploads.c.project_id, uploads.c.data,
    ).where(uploads.c.id.in_([row["data"].get("source_file_id") for row in evidence]))).mappings()}
    sample_versions = {row["id"]: row["version"] for row in records if row["kind"] == "sample"}
    effective = []
    for item in evidence:
        file = files.get(item["data"].get("source_file_id"))
        data = item["data"]
        if (file and file["project_id"] == project["id"] and file["data"].get("sample_id") == item["parent_id"] and
            (item["kind"] != "test" or (data.get("source_sha256") == file["data"].get("sha256") and
                                       data.get("sample_version") == sample_versions.get(item["parent_id"])))):
            effective.append(item)
    evidence_missing = [kind for kind in STAGE_REQUIREMENTS[stage] if kind in {"test", "characterization"}
                        and not any(item["kind"] == kind for item in effective)]
    metrics = {}
    for item in effective:
        for metric in item["data"].get("metrics", []):
            metrics.setdefault((metric["name"], metric["unit"], metric.get("condition", "")), []).append(
                {"value": metric["value"], "source_id": item["id"]},
            )
    targets = []
    for goal in project["data"].get("targets", []):
        readings = metrics.get((goal["name"], goal["unit"], goal["condition"]), [])
        targets.append({**goal, "readings": readings, "met": bool(readings) and all(
            OPS[goal["operator"]](value["value"], goal["value"]) for value in readings),
        })
    risks = [row for row in records if row["kind"] in {"risk", "deviation"} and row["data"]["status"] != "closed"]
    technical_required = stage in {"pilot", "scaleup"}
    risk_assessed = bool(labels["risk"] or labels["deviation"] or labels["risk_assessment"])
    pending = [f"缺少 {kind} 记录" for kind in missing_kinds]
    pending.extend(f"缺少有效 {kind} 原始证据" for kind in evidence_missing)
    pending.extend(f"目标未达成或缺实测值：{goal['name']}" for goal in targets if not goal["met"])
    if technical_required and not targets:
        pending.append("项目尚未定义技术指标目标")
    if risks:
        pending.append("存在未关闭风险")
    elif technical_required and not risk_assessed:
        pending.append("当前阶段尚未登记风险评估")
    basis = {row["id"]: row["version"] for row in records
             if row["kind"] in {"material", "formula", "batch", "sample", "test", "characterization", "risk", "deviation", "risk_assessment"}}
    reviews = [row for row in records if row["kind"] == "review" and
               row["parent_id"] == selected["id"] and row["data"]["stage"] == stage]
    return {
        "basis_versions": basis, "stage": stage, "stage_label": STAGES[stage], "field_completeness": {
            "required": len(STAGE_REQUIREMENTS[stage]), "present": len(STAGE_REQUIREMENTS[stage]) - len(missing_kinds),
        },
        "evidence_complete": not missing_kinds and not evidence_missing,
        "evidence_ids": [item["id"] for item in evidence],
        "valid_evidence_ids": [item["id"] for item in effective],
        "targets": targets, "open_risk_ids": [risk["id"] for risk in risks],
        "risk_status": "待评估" if not risk_assessed else ("待处理" if risks else "已处理"),
        "approvals": [{"id": item["id"], "status": item["data"]["approval"],
                       "current": (item["data"]["target_version"] == selected["version"] and
                                   item["data"]["project_version"] == project["version"] and
                                   item["data"].get("assessment", {}).get("basis_versions", basis) == basis)}
                      for item in reviews],
        "technically_ready": not pending, "pending": pending,
        "next_stage": next_stage(stage),
    }


def next_stage(stage):
    stages = list(STAGES)
    index = stages.index(stage) + 1
    return stages[index] if index < len(stages) else None


def _change_object(conn, user, row, data, kind):
    result = {**row, "version": row["version"] + 1, "updated_at": now(), "data": data}
    conn.execute(update(objects).where(objects.c.id == row["id"]).values(
        version=result["version"], updated_at=result["updated_at"], data=data,
    ))
    audit(conn, kind, user["username"], {"before": row["data"], "after": data, "version": result["version"]},
          project_id=project_of(row), object_id=row["id"])
    return result


def update_object(conn, user, object_id, command: RiskUpdate | ReviewDecision | TaskUpdate):
    kind = "risk" if isinstance(command, RiskUpdate) else "review" if isinstance(command, ReviewDecision) else "task"
    if kind == "task":
        conn.execute(select(migrations.c.version).where(migrations.c.version == 1).with_for_update()).scalar_one()
    row = object_for(conn, user, object_id, kinds={"risk", "deviation"} if kind == "risk" else {kind},
                     write=True, lock=True)
    if row["version"] != command.version:
        raise conflict("对象版本已变化，请刷新后重试")
    data = {**row["data"]}
    if kind == "risk":
        transitions = {"open": {"mitigating"}, "mitigating": {"review"}, "review": {"mitigating", "closed"}}
        if command.status not in transitions.get(data["status"], set()):
            raise conflict("风险状态流转不合法")
        if command.status == "closed":
            if user["role"] != "admin" or not command.evidence_id:
                raise HTTPException(403, "关闭风险须由管理员复核并提供证据")
            evidence = object_for(conn, user, command.evidence_id, kinds={"test", "characterization"})
            if project_of(evidence) != project_of(row):
                raise HTTPException(422, "关闭依据必须属于当前项目")
            data.update(closed_at=now(), closed_by=user["username"], review_status="approved")
        data.update(status=command.status, measure=command.measure, evidence_id=command.evidence_id)
    elif kind == "review":
        if user["role"] != "admin":
            raise HTTPException(403, "阶段评审审批需要管理员权限")
        if data["approval"] != "pending":
            raise conflict("当前评审已处理")
        target = object_for(conn, user, row["parent_id"], lock=True)
        project = object_for(conn, user, project_of(row), lock=True)
        if target["version"] != data["target_version"] or project["version"] != data["project_version"]:
            raise conflict("评审对象或项目版本已变化")
        assessment = stage_assessment(conn, user, target, data["stage"])
        if command.decision == "approved" and not assessment["technically_ready"]:
            raise conflict("评审条件未满足：" + "、".join(assessment["pending"]))
        data.update(approval=command.decision, rationale=command.rationale, assessment=assessment,
                    approved_by=user["username"], decided_at=now())
    else:
        if data["status"] in {"completed", "cancelled"}:
            raise conflict("已结束任务不能修改")
        _validate_assignee(conn, project_of(row), command.assignee)
        if command.assignee != data["assignee"]:
            data.pop("schedule", None)
        data.update(command.model_dump(mode="json", exclude={"version"}))
    return _change_object(conn, user, row, data, f"{row['kind']}_update")


def change_membership(conn, user, project_id, command: ProjectMember):
    if user["role"] != "admin":
        raise HTTPException(403, "项目授权需要管理员权限")
    object_for(conn, user, project_id, kinds={"project"}, lock=True)
    if conn.execute(select(accounts.c.username).where(
        accounts.c.username == command.username,
    )).scalar_one_or_none() is None:
        raise HTTPException(422, "账户不存在")
    condition = (members.c.project_id == project_id) & (members.c.username == command.username)
    conn.execute(delete(members).where(condition))
    if command.role:
        conn.execute(members.insert().values(project_id=project_id, username=command.username, role=command.role))
    return audit(conn, "membership", user["username"], command.model_dump(), project_id=project_id)


def history(conn, user, *, project_id=None, module_key=None, kind=None, actor=None, object_id=None,
            since=None, until=None, limit=30, offset=0, kinds=None):
    statement = select(events).where(scope(conn, user, events))
    if project_id:
        check_project(conn, user, project_id)
        statement = statement.where(events.c.project_id == project_id)
    for column, value in ((events.c.module_key, module_key), (events.c.kind, kind),
                          (events.c.actor, actor), (events.c.object_id, object_id)):
        if value:
            statement = statement.where(column == value)
    if since:
        statement = statement.where(events.c.created_at >= since)
    if until:
        statement = statement.where(events.c.created_at < until)
    if kinds:
        statement = statement.where(events.c.kind.in_(kinds))
    return [dict(row) for row in conn.execute(statement.order_by(
        events.c.created_at.desc(), events.c.id.desc(),
    ).limit(limit).offset(offset)).mappings()]


def operation_record(conn, user, module_key, operation_type, values, *, ai_generated=False,
                     target=None, result=None):
    record_id = new_id("opr")
    record = {
        "record_id": record_id, "module_key": module_key, "operation_type": operation_type,
        "values": values, "research_context": {"id": target["id"]} if target else None,
        "object_id": result["id"] if result else (target["id"] if target else None),
        "ai_generated": ai_generated, "actor": user["username"], "created_at": now(),
    }
    audit(conn, "operation", user["username"], record, module_key=module_key, event_id=record_id,
          project_id=project_of(result or target) if result or target else None,
          object_id=record["object_id"])
    return record


def advance_stage(conn, user, project_id, command):
    if user["role"] != "admin":
        raise HTTPException(403, "阶段流转需要管理员权限")
    row = object_for(conn, user, project_id, kinds={"project"}, write=True, lock=True)
    if row["version"] != command.version:
        raise conflict("项目版本已变化")
    assessment = stage_assessment(conn, user, row, row["data"]["stage"])
    if not assessment["next_stage"]:
        raise conflict("项目已经处于最后一个阶段")
    if not any(item["id"] == command.review_id and item["status"] == "approved" and item["current"]
               for item in assessment["approvals"]):
        raise conflict("项目阶段流转需要当前版本的已通过评审")
    if not assessment["technically_ready"]:
        raise conflict("当前阶段条件未满足")
    return _change_object(conn, user, row, {**row["data"], "stage": assessment["next_stage"]}, "stage_advance")


def update_project(conn, user, project_id, command):
    row = object_for(conn, user, project_id, kinds={"project"}, write=True, lock=True)
    if row["version"] != command.version:
        raise conflict("项目版本已变化")
    target_keys = {(item.name, item.unit, item.condition) for item in command.targets}
    if len(target_keys) != len(command.targets):
        raise HTTPException(422, "项目指标目标重复")
    return _change_object(conn, user, row, {
        **row["data"], **command.model_dump(mode="json", exclude={"version"})
    }, "project_update")
