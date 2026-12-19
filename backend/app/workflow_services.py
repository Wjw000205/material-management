from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
from html import escape
import io
import json
import secrets
from zipfile import ZIP_DEFLATED, ZipFile

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import HTTPException
from sqlalchemy import select

from .business import (
    _change_object, check_project, check_resource, conflict, create_object, list_objects,
    object_for, project_of, stage_assessment,
)
from .repository import accounts, migrations, new_id, now, objects, uploads

EXTRA_PARENTS = {
    "budget_request": {"project"}, "process_freeze": {"formula", "batch"},
    "quality_release": {"sample", "batch"}, "sample_package": {"project"},
    "lab_note": {"batch", "sample"}, "simulation": {"formula", "batch", "sample"},
    "report_subscription": {"project"}, "artifact": {"project"},
}


def _require_admin(user):
    if user["role"] != "admin":
        raise HTTPException(403, "该办理需要管理员权限")


def _each_file(conn, user, project_id, ids):
    if len(ids) != len(set(ids)):
        raise HTTPException(422, "附件编号重复")
    for file_id in sorted(ids):
        file = conn.execute(select(uploads.c.id, uploads.c.owner, uploads.c.project_id, uploads.c.data).where(
            uploads.c.id == file_id,
        ).with_for_update()).mappings().first()
        check_resource(conn, user, file, write=True)
        if file["project_id"] != project_id:
            raise HTTPException(422, "附件不属于当前项目")
        yield file


def prepare(conn, user, parent, data):
    kind = data["kind"]
    project_id = project_of(parent)
    if kind == "budget_request":
        return {**data, "status": "pending"}
    if kind == "process_freeze":
        return {**data, "status": "frozen", "frozen_at": now(), "frozen_by": user["username"],
                "source_version": parent["version"]}
    if kind == "quality_release":
        _require_admin(user)
        review = object_for(conn, user, data["review_id"], kinds={"review"}, lock=True)
        if review["parent_id"] != parent["id"] or review["data"]["approval"] != "approved":
            raise conflict("放行需要当前对象的已通过评审")
        assessment = stage_assessment(conn, user, parent, review["data"]["stage"])
        current = any(item["id"] == review["id"] and item["current"] for item in assessment["approvals"])
        if not current or not assessment["valid_evidence_ids"] or not assessment["technically_ready"]:
            raise conflict("当前版本或证据不满足放行要求")
        return {**data, "status": "released", "released_at": now(), "released_by": user["username"],
                "target_version": parent["version"], "evidence_ids": assessment["valid_evidence_ids"]}
    if kind in {"sample_package", "lab_note"}:
        attached = list(_each_file(conn, user, project_id, data["file_ids"]))
        if kind == "sample_package":
            ids = set(data["sample_ids"])
            if len(ids) != len(data["sample_ids"]):
                raise HTTPException(422, "样品编号重复")
            for key in ids:
                sample = object_for(conn, user, key, kinds={"sample"})
                if project_of(sample) != project_id:
                    raise HTTPException(422, "送样包中的样品必须属于当前项目")
            if any(item["data"].get("sample_id") not in ids for item in attached):
                raise HTTPException(422, "附件应属于送样包中的样品")
            return {**data, "status": "prepared"}
        return {**data, "status": "unsigned"}
    if kind == "simulation":
        from .simulation import configuration
        mode, reason = configuration()
        return {**data, "status": "queued" if mode else "awaiting_manual_result",
                "engine": mode or "manual", "configuration": reason, "logs": []}
    if kind == "report_subscription":
        for username in set(data["recipients"]):
            account = conn.execute(select(accounts).where(accounts.c.username == username)).mappings().first()
            if account is None:
                raise HTTPException(422, f"订阅账户不存在：{username}")
            check_project(conn, dict(account), project_id)
        return {**data, "status": "active", "next_run_at": now(), "last_run": None}
    return data


def change_extra(conn, user, key, kind, command):
    if kind == "budget_request":
        _require_admin(user)
        budget = object_for(conn, user, key, kinds={kind}, write=True)
        object_for(conn, user, budget["project_id"], kinds={"project"}, write=True, lock=True)
    row = object_for(conn, user, key, kinds={kind}, write=True, lock=True)
    if row["version"] != command.version:
        raise conflict("对象版本已变化，请刷新")
    data = {**row["data"]}
    values = command.model_dump(mode="json", exclude={"version"})
    if kind == "budget_request":
        valid = {"pending": {"approved", "rejected"}, "approved": {"adopted"}}
        if command.decision not in valid.get(data["status"], set()):
            raise conflict("预算状态流转不合法")
        data.update(status=command.decision, rationale=command.rationale, decided_at=now(),
                    decided_by=user["username"])
        if command.decision == "adopted":
            previous = conn.execute(select(objects.c.data).where(
                objects.c.kind == "budget_request", objects.c.project_id == row["project_id"],
            ).with_for_update()).scalars()
            data["baseline_revision"] = 1 + max((item.get("baseline_revision", 0) for item in previous), default=0)
    elif kind == "lab_note":
        if data["status"] == "signed":
            raise conflict("已签署记录不可修改")
        if values:
            data.update(values)
        else:
            digest = hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            data.update(status="signed", signed_by=user["username"], signed_at=now(),
                        signed_content_version=row["version"], signed_sha256=digest)
    elif kind == "simulation":
        if data["status"] not in {"awaiting_manual_result", "queued", "failed"}:
            raise conflict("仿真当前状态不允许人工登记")
        if command.status == "completed":
            if not command.result_file_id:
                raise HTTPException(422, "需提供仿真结果文件 ID")
            list(_each_file(conn, user, row["project_id"], [command.result_file_id]))
        data.update(status=command.status, completed_by=user["username"], result_file_id=command.result_file_id,
                    logs=[*data["logs"], {"time": now(), "actor": user["username"], "text": command.log}])
    return _change_object(conn, user, row, data, f"{kind}_update")


def build_report(conn, user, command, *, recipients=None):
    project = object_for(conn, user, command.project_id, kinds={"project"}, write=True)
    if command.object_ids:
        rows = [object_for(conn, user, key) for key in dict.fromkeys(command.object_ids)]
        if any(project_of(item) != project["id"] for item in rows):
            raise HTTPException(422, "导出对象须属于当前项目")
    else:
        rows = list_objects(conn, user, project_id=project["id"])
    rows = [item for item in rows if item["kind"] not in {"artifact", "report_subscription"}]
    if command.mode == "export" and not command.redact:
        from .testing_data import test_observations

        rows = [{**item, "data": {**item["data"], "rows": test_observations(conn, item["id"])}}
                if item["kind"] == "test" else item for item in rows]
    manifest = {
        "project_id": project["id"], "generated_at": now(), "mode": command.mode,
        "redacted": command.redact, "watermark": command.watermark,
        "records": [{"id": item["id"], "kind": item["kind"], "version": item["version"]} for item in rows],
    }
    if recipients:
        manifest["recipients"] = recipients
    if command.redact:
        selected = ("id", "kind", "project_id", "parent_id", "version", "created_at", "updated_at")
        rows = [{key: item[key] for key in selected} for item in rows]
    package = io.BytesIO()
    with ZipFile(package, "w", ZIP_DEFLATED) as archive:
        archive.writestr("records.json", json.dumps(
            {"watermark": command.watermark, "records": rows}, ensure_ascii=False, indent=2,
        ))
        heading = "研发项目报表" if command.mode == "report" else "研发数据导出"
        title = project["id"] if command.redact else project["name"]
        table = "".join(
            "<tr>" + "".join("<td>" + escape(str(item[key])) + "</td>" for key in
                            (("kind", "id", "version") if command.redact else ("kind", "name", "version"))) + "</tr>"
            for item in rows
        )
        archive.writestr("report.html", (
            '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>' + heading +
            '</title><style>.watermark{color:#52615f;border-bottom:1px solid #9ca9a6;padding:0.5em}</style>'
            '<body><h1>' + heading + '</h1><p class="watermark">' + escape(command.watermark) +
            '</p><p>' + escape(title) + '</p><table><thead><tr><th>类型</th><th>记录</th><th>版本</th></tr></thead><tbody>' +
            table + '</tbody></table></body></html>'
        ))
        if command.mode == "export" and not command.redact:
            from .testing_data import file_row, original_bytes

            file_ids = sorted({key for item in rows for key in [
                item["data"].get("source_file_id"), item["data"].get("result_file_id"),
                *item["data"].get("file_ids", []),
            ] if key})
            raw_total = 0
            for file_id in file_ids:
                row = file_row(conn, user, file_id, content=True)
                if row["project_id"] != project["id"]:
                    raise HTTPException(422, "导出附件与项目归属不一致")
                raw = original_bytes(row)
                raw_total += len(raw)
                if raw_total > 10 * 1024 * 1024:
                    raise HTTPException(422, "原始附件总量超过10MB，请缩小导出范围")
                archive.writestr("files/" + file_id, raw)
            manifest["file_ids"] = file_ids
        archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    content = package.getvalue()
    suffix = ".zip"
    if command.password:
        salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
        key = hashlib.scrypt(command.password.get_secret_value().encode(), salt=salt, n=2**15, r=8, p=1,
                             dklen=32, maxmem=64 * 1024 * 1024)
        content = b"NMEXP1" + salt + nonce + AESGCM(key).encrypt(nonce, content, b"NMEXP1")
        suffix = ".nmexp"
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(422, "生成结果超过10MB，请缩小查询范围")
    file_id = new_id("artifact")
    filename = f"{file_id}{suffix}"
    sha = hashlib.sha256(content).hexdigest()
    created_at = now()
    conn.execute(uploads.insert().values(
        id=file_id, owner=user["username"], project_id=project["id"], created_at=created_at,
        data={"upload_id": file_id, "original_name": filename, "sha256": sha, "status": "generated",
              "module_key": "reports", "created_at": created_at, "size_bytes": len(content),
              "recipients": recipients},
        content=content,
    ))
    return create_object(conn, user, {
        "kind": "artifact", "name": filename, "parent_id": project["id"],
        "source_file_id": file_id, "manifest": manifest, "sha256": sha, "status": "generated",
    }, module_key="reports")


def _resource_intervals(resources):
    by_resource = {}
    for entry in resources:
        for window in entry.windows:
            if window.start >= window.end:
                raise HTTPException(422, f"资源时间窗口无效：{entry.resource}")
            by_resource.setdefault(entry.resource, []).append((window.start, window.end))
    for key, windows in by_resource.items():
        # A shift boundary inside continuous availability is not a scheduling gap.
        merged = []
        for start, end in sorted(windows):
            if merged and start <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], end))
            else:
                merged.append((start, end))
        by_resource[key] = merged
    return by_resource


def schedule(conn, user, command):
    # Serialize reservation writers across projects. Conflict queries do not expose other projects' records.
    conn.execute(select(migrations.c.version).where(migrations.c.version == 1).with_for_update()).scalar_one()
    project = object_for(conn, user, command.project_id, kinds={"project"}, write=True, lock=True)
    entries = {item.task_id: item for item in command.tasks}
    if len(entries) != len(command.tasks):
        raise HTTPException(422, "排程任务编号重复")
    task_rows = {}
    for task_id in sorted(entries):
        row = object_for(conn, user, task_id, kinds={"task"}, write=True, lock=True)
        task_rows[task_id] = row
        if project_of(row) != project["id"] or row["version"] != entries[task_id].version:
            raise conflict("任务归属或版本已变化")
        if row["data"]["status"] in {"completed", "cancelled"}:
            raise conflict("已结束任务不能排程")

    availability = _resource_intervals(command.availability)
    occupied = _resource_intervals(command.occupied)
    other_tasks = conn.execute(select(objects.c.id, objects.c.data).where(objects.c.kind == "task")).mappings()
    for item in other_tasks:
        slot = item["data"].get("schedule")
        if item["id"] not in entries and slot and item["data"]["status"] != "cancelled":
            start, end = datetime.fromisoformat(slot["start"]), datetime.fromisoformat(slot["end"])
            for resource in (item["data"]["assignee"], slot["equipment"]):
                occupied.setdefault(resource, []).append((start, end))

    planned, result = {}, []
    while len(planned) < len(entries):
        ready = sorted(key for key, task in entries.items() if key not in planned and
                       set(task.dependencies) <= planned.keys())
        if not ready:
            raise HTTPException(422, "任务存在循环或未纳入本次排程的依赖")
        for key in ready:
            task, row = entries[key], task_rows[key]
            worker = row["data"]["assignee"]
            duration = timedelta(minutes=task.duration_minutes)
            after = max((planned[dep][1] for dep in task.dependencies), default=None)
            windows = sorted((max(left[0], right[0]), min(left[1], right[1]))
                             for left in availability.get(worker, []) for right in availability.get(task.equipment, []))
            blocks = sorted(occupied.get(worker, []) + occupied.get(task.equipment, []))
            for start, end in windows:
                if after:
                    start = max(start, after)
                for left, right in blocks:
                    if start < right and start + duration > left:
                        start = right
                if start + duration <= end:
                    planned[key] = (start, start + duration)
                    for resource in (worker, task.equipment):
                        occupied.setdefault(resource, []).append(planned[key])
                    break
            if key not in planned:
                raise conflict(f"{row['name']}：负责人和设备没有足够的共同可用时段")
    for task_id, (start, end) in planned.items():
        row, entry = task_rows[task_id], entries[task_id]
        slot = {"start": start.astimezone(timezone.utc).isoformat(), "end": end.astimezone(timezone.utc).isoformat(),
                "equipment": entry.equipment, "dependencies": entry.dependencies,
                "duration_minutes": entry.duration_minutes, "rule_version": "availability-v2"}
        result.append(_change_object(conn, user, row, {**row["data"], "schedule": slot}, "task_schedule"))
    return result
