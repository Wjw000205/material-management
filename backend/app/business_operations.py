from datetime import date
from decimal import Decimal, InvalidOperation

from fastapi import HTTPException
from pydantic import ValidationError

from .business import conflict, create_object, object_for, operation_record, project_of
from .business_models import Characterization, Material, Project, Sample
from .operations import operation_fields


def validate_values(template, operation_type, values):
    result, errors = {}, []
    fields = {field["key"]: field for field in operation_fields(template, operation_type)}
    for key in values.keys() - fields.keys():
        errors.append({"loc": ["values", key], "msg": "未知字段"})
    for key, field in fields.items():
        value = values.get(key)
        label = field["label"]
        if value is None or isinstance(value, str) and not value.strip():
            if field.get("required"):
                errors.append({"loc": ["values", key], "msg": f"{label}必填"})
            continue
        kind = field["type"]
        if kind == "number":
            try:
                if not isinstance(value, (str, int, float)) or isinstance(value, bool):
                    raise InvalidOperation()
                parsed = Decimal(str(value))
                if not parsed.is_finite() or abs(parsed) > Decimal("1e15"):
                    raise InvalidOperation()
                result[key] = float(parsed)
            except InvalidOperation:
                errors.append({"loc": ["values", key], "msg": f"{label}需要有限数值（绝对值不超过 10¹⁵）"})
            continue
        if not isinstance(value, str) or len(value) > 4000:
            errors.append({"loc": ["values", key], "msg": f"{label}需要长度不超过4000的文本"})
            continue
        value = value.strip()
        try:
            if kind == "date":
                value = date.fromisoformat(value).isoformat()
        except ValueError:
            errors.append({"loc": ["values", key], "msg": f"{label}需要有效日期（YYYY-MM-DD）"})
            continue
        if field["options"] and value not in field["options"]:
            errors.append({"loc": ["values", key], "msg": f"{label}需要使用表单提供的选项"})
            continue
        result[key] = value
    if errors:
        raise HTTPException(422, errors)
    return result


def submit_operation(conn, user, module_key, request, template, *, demo):
    if user["role"] == "viewer":
        raise HTTPException(403, "当前账户只有查看权限")
    if template["category"] == "系统治理" and user["role"] != "admin":
        raise HTTPException(403, "系统治理办理需要管理员权限")
    values = validate_values(template, request.operation_type, request.values)
    object_id = (request.context.get("research_object") or {}).get("id")
    target = None
    if object_id and not demo:
        target = object_for(conn, user, object_id, write=True, lock=True)
        version = request.context["research_object"].get("version")
        if version is not None and int(version) != target["version"]:
            raise conflict("当前研发对象版本已变化")
    if not demo:
        payload = business_command(module_key, request.operation_type, values, target)
        if target and payload.kind not in {"project", "material"}:
            parent = object_for(conn, user, payload.parent_id, write=True)
            if project_of(parent) != project_of(target):
                raise HTTPException(422, "表单关联对象与工作台对象不属于同一项目")
        result = create_object(conn, user, payload, module_key=module_key)
    else:
        result = None
    return operation_record(conn, user, module_key, request.operation_type, values,
                            ai_generated=request.ai_generated, target=target, result=result)


def business_command(module_key, operation, values, target):
    try:
        if (module_key, operation) == ("project-initiation", "project_declare"):
            return Project(kind="project", name=values["project_name"], family=values["material_family"],
                           description=values["description"])
        if operation == "material_import" and target and target["kind"] == "project":
            return Material(kind="material", name=values["material_name"], parent_id=target["id"],
                            family=values["material_family"], description=values["source_data"])
        if operation == "sample_register":
            return Sample(kind="sample", name=values["sample_code"], parent_id=values["parent_batch"],
                          description=values["process_route"])
        if operation == "characterization_bind":
            return Characterization(kind="characterization", name=values["result_id"],
                                    parent_id=values["sample_code"], method=values["characterization_type"],
                                    source_file_id=values["evidence_refs"], description=values["structure_summary"])
    except ValidationError as error:
        raise HTTPException(422, error.errors(include_context=False, include_url=False)) from error
    raise HTTPException(409, "当前模板未接入正式业务命令，请使用研发业务工作台对应入口")
