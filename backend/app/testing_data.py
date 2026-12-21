from fastapi import HTTPException
from sqlalchemy import delete, func, select, update

from .business import check_resource, conflict, missing, object_for, project_of, scope
from .repository import audit, new_id, now, objects, observations, row_for, uploads
from .upload_service import UploadValidationError, map_import, upload_storage_path

UPLOAD_COLUMNS = [column for column in uploads.c if column.name != "content"]


def file_row(conn, user, upload_id, *, write=False, lock=False, content=False):
    stmt = select(*(list(uploads.c) if content else UPLOAD_COLUMNS)).where(uploads.c.id == upload_id)
    row = conn.execute(stmt.with_for_update() if lock else stmt).mappings().first()
    check_resource(conn, user, row, write=write)
    recipients = row["data"].get("recipients")
    if recipients and user["role"] != "admin" and user["username"] not in {*recipients, row["owner"]}:
        raise missing()
    return row


def list_uploads(conn, user, limit, offset):
    conditions = (scope(conn, user, uploads), uploads.c.data["module_key"].as_string() == "data-import")
    total = conn.scalar(select(func.count()).select_from(uploads).where(*conditions))
    stmt = select(*UPLOAD_COLUMNS).where(*conditions).order_by(
        uploads.c.created_at.desc(), uploads.c.id.desc(),
    ).limit(limit).offset(offset)
    return total, [public_upload(row) for row in conn.execute(stmt).mappings()]


def public_upload(row):
    return {**row["data"], "project_id": row["project_id"], "import_id": row["import_id"],
            "uploaded_by": None if row["owner"] == "__legacy__" else row["owner"]}


def store_file(conn, user, metadata, content, *, demo=False):
    check_resource(conn, user, {"owner": user["username"], "project_id": None}, write=True)
    sample = material = None
    if metadata.get("sample_id") and not demo:
        sample = object_for(conn, user, metadata["sample_id"], kinds={"sample"}, write=True)
    if metadata.get("material_object_id") and not demo:
        material = object_for(conn, user, metadata["material_object_id"], kinds={"material"}, write=True)
    if sample and material:
        batch = row_for(conn, objects, sample["parent_id"])
        formula = row_for(conn, objects, batch["parent_id"])
        if formula["parent_id"] != material["id"]:
            raise HTTPException(422, "样品不属于指定材料")
    project_id = project_of(sample or material) if sample or material else None
    row = {
        "id": metadata["upload_id"], "project_id": project_id, "owner": user["username"],
        "data": metadata, "created_at": metadata["created_at"], "import_id": None,
    }
    conn.execute(uploads.insert().values(**row, content=content))
    audit(conn, "upload", user["username"], {"sha256": metadata["sha256"]}, project_id=project_id,
          object_id=row["id"], module_key="data-import")
    return public_upload(row)


def original_bytes(row):
    if row["content"] is not None:
        return row["content"]
    try:
        return upload_storage_path(row["data"]["stored_name"]).read_bytes()
    except (FileNotFoundError, KeyError) as error:
        raise missing() from error


def remove_file(conn, user, upload_id):
    row = file_row(conn, user, upload_id, write=True, lock=True)
    if row["import_id"]:
        raise conflict("已导入的原文件由测试证据引用，不能删除")
    if row["owner"] == "__legacy__":
        raise conflict("历史文件需要管理员先完成原文件恢复")
    for data in conn.execute(select(objects.c.data).where(objects.c.project_id == row["project_id"])).scalars():
        if upload_id in {data.get("source_file_id"), data.get("result_file_id"), *data.get("file_ids", [])}:
            raise conflict("原文件已被业务记录引用")
    conn.execute(delete(uploads).where(uploads.c.id == upload_id))
    audit(conn, "upload_delete", user["username"], {"sha256": row["data"]["sha256"]},
          project_id=row["project_id"], object_id=upload_id, module_key="data-import")


def import_file(conn, user, upload_id, command, *, confirm=False):
    row = file_row(conn, user, upload_id, write=True, lock=confirm, content=True)
    sample = object_for(conn, user, command.sample_id, kinds={"sample"}, write=True)
    project_id = project_of(sample)
    metadata = row["data"]
    if row["owner"] == "__legacy__":
        raise conflict("历史上传缺少校验过的归属，需要管理员恢复后重新登记")
    if row["project_id"] and row["project_id"] != project_id:
        raise HTTPException(422, "原文件与样品属于不同项目")
    if metadata.get("sample_id") and metadata["sample_id"] != sample["id"]:
        raise HTTPException(422, "原文件已绑定到其他样品")
    if metadata.get("material_object_id"):
        batch = row_for(conn, objects, sample["parent_id"])
        formula = row_for(conn, objects, batch["parent_id"])
        if metadata["material_object_id"] != formula["parent_id"]:
            raise HTTPException(422, "原文件已绑定到其他材料")
    request = command.model_dump(mode="json")
    if row["import_id"]:
        test = row_for(conn, objects, row["import_id"], lock=confirm)
        if test["data"]["mapping"] != request:
            raise conflict("该文件已有不同的正式导入记录")
        return _receipt(test)
    mapped = map_import(original_bytes(row), metadata, command)
    if not confirm:
        return {key: value for key, value in mapped.items() if key != "rows"}
    if mapped["error_rows"] or not mapped["valid_rows"]:
        raise HTTPException(422, {"message": "导入校验未通过", "valid_rows": mapped["valid_rows"],
                                  "error_rows": mapped["error_rows"], "errors": mapped["errors"]})
    timestamp = now()
    data = {
        **{key: value for key, value in mapped.items() if key != "rows"},
        "source_file_id": upload_id, "source_sha256": metadata["sha256"],
        "mapping": request, "imported_by": user["username"], "imported_at": timestamp,
        "status": "imported", "import_version": 1, "sample_version": sample["version"],
    }
    test = {
        "id": new_id("test"), "kind": "test", "project_id": project_id, "parent_id": sample["id"],
        "owner": user["username"], "name": command.name, "version": 1,
        "created_at": timestamp, "updated_at": timestamp, "data": data,
    }
    conn.execute(objects.insert().values(**test))
    conn.execute(observations.insert(), [
        {"test_id": test["id"], "line": row["line"], "data": {"x": row["x"], "values": row["values"]}}
        for row in mapped["rows"]
    ])
    conn.execute(update(uploads).where(uploads.c.id == upload_id).values(
        project_id=project_id, import_id=test["id"],
        data={**metadata, "sample_id": sample["id"], "import_status": "imported"},
    ))
    audit(conn, "import", user["username"], _receipt(test), project_id=project_id,
          object_id=test["id"], module_key="data-import")
    return _receipt(test)


def _receipt(test):
    return {"test_id": test["id"], "version": test["version"], **test["data"]}



def test_observations(conn, test_id, *, limit=None, offset=0):
    stmt = select(observations.c.line, observations.c.data).where(
        observations.c.test_id == test_id,
    ).order_by(observations.c.line)
    if limit is not None:
        stmt = stmt.limit(limit).offset(offset)
    return [{"line": row["line"], **row["data"]} for row in conn.execute(stmt).mappings()]
