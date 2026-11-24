from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .agent import build_agent_response
from .ai_client import MaterialAIClient
from .ai_tools import registered_ai_tools, run_registered_ai_tool
from .auth import authenticate_user, session_from_authorization
from .catalog import MATERIALS, PROJECTS
from .material_comparison import compare_material_objects
from .material_profile import material_object_profile
from .material_search import search_material_entities
from .operations import (
    ai_fill_operation_values,
    build_operation_template,
    missing_required_operation_fields,
    operation_definition,
)
from .repository import repository
from .upload_service import (
    MAX_UPLOAD_BYTES,
    UploadValidationError,
    prepare_material_upload,
    upload_storage_path,
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)


class ProjectDraftRequest(BaseModel):
    prompt: str = Field(min_length=2, max_length=2000)


class AgentRunRequest(BaseModel):
    module_key: str = Field(min_length=1, max_length=128)
    instruction: str = Field(min_length=2, max_length=3000)
    context: dict[str, Any] = Field(default_factory=dict)


class AiToolRunRequest(BaseModel):
    module_key: str = Field(min_length=1, max_length=128)
    instruction: str = Field(min_length=2, max_length=3000)
    context: dict[str, Any] = Field(default_factory=dict)


class OperationAiFillRequest(BaseModel):
    operation_type: str = Field(min_length=1, max_length=80)
    instruction: str = Field(min_length=2, max_length=3000)
    current_values: dict[str, Any] = Field(default_factory=dict)
    context: dict[str, Any] = Field(default_factory=dict)


class OperationSubmitRequest(BaseModel):
    operation_type: str = Field(min_length=1, max_length=80)
    values: dict[str, Any] = Field(default_factory=dict)
    ai_generated: bool = False
    context: dict[str, Any] = Field(default_factory=dict)


class MaterialCompareRequest(BaseModel):
    object_ids: list[str] = Field(min_length=2, max_length=4)


class LoginRequest(BaseModel):
    username: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=3, max_length=128)


app = FastAPI(
    title="新材料研发项目管理系统",
    description="面向新材料研发项目、配方、实验、测试、表征和AI工具调用的管理后端。",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/system/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "system": "new-material-rd-management",
        "data_source": repository.source,
    }


@app.post("/auth/login")
def auth_login(request: LoginRequest) -> dict[str, Any]:
    session = authenticate_user(request.username, request.password)
    if session is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return session


@app.get("/auth/session")
def auth_session(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    session = session_from_authorization(authorization)
    if session is None:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return {
        "authenticated": True,
        **session,
    }


@app.get("/workspace/navigation")
def bootstrap() -> dict[str, Any]:
    return repository.bootstrap()


@app.get("/workspace/modules")
def list_modules() -> list[dict[str, Any]]:
    return repository.list_modules()


@app.get("/workspace/modules/{module_key}/records")
def module_records(module_key: str) -> list[dict[str, Any]]:
    if repository.get_module(module_key) is None:
        raise HTTPException(status_code=404, detail="Module not found")
    return repository.list_module_records(module_key)


@app.get("/workspace/modules/{module_key}/page-data")
def module_page_data(module_key: str) -> dict[str, Any]:
    page = repository.page_data(module_key)
    if page is None:
        raise HTTPException(status_code=404, detail="Module page data not found")
    return page


@app.post("/testing/data-uploads", status_code=201)
async def create_data_upload(
    file: UploadFile = File(...),
    material_object_id: str = Form(default=""),
    sample_id: str = Form(default=""),
    instrument: str = Form(default=""),
    data_type: str = Form(default="通用测试数据"),
) -> dict[str, Any]:
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    try:
        upload = prepare_material_upload(
            file.filename or "",
            file.content_type,
            content,
            {
                "material_object_id": material_object_id,
                "sample_id": sample_id,
                "instrument": instrument,
                "data_type": data_type,
            },
        )
    except UploadValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    repository.create_data_upload(upload)
    return {
        "status": "stored",
        "upload": upload,
        "message": f"{upload['original_name']}已保存并完成{upload['row_count']}行测试数据解析。",
    }


@app.get("/testing/data-uploads")
def list_data_uploads(
    module_key: str = Query(default="data-import", max_length=128),
    limit: int = Query(default=20, ge=1, le=100),
) -> dict[str, Any]:
    uploads = repository.list_data_uploads(module_key, limit)
    return {"total": len(uploads), "uploads": uploads, "storage": repository.source}


@app.get("/testing/data-uploads/{upload_id}")
def get_data_upload(upload_id: str) -> dict[str, Any]:
    upload = repository.get_data_upload(upload_id)
    if upload is None:
        raise HTTPException(status_code=404, detail="Data upload not found")
    return upload


@app.get("/testing/data-uploads/{upload_id}/download")
def download_data_upload(upload_id: str) -> FileResponse:
    upload = repository.get_data_upload(upload_id)
    if upload is None:
        raise HTTPException(status_code=404, detail="Data upload not found")
    path = upload_storage_path(upload["stored_name"])
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Stored file not found")
    return FileResponse(
        path,
        media_type=upload.get("content_type") or "application/octet-stream",
        filename=upload["original_name"],
    )


@app.delete("/testing/data-uploads/{upload_id}")
def delete_data_upload(upload_id: str) -> dict[str, Any]:
    upload = repository.delete_data_upload(upload_id)
    if upload is None:
        raise HTTPException(status_code=404, detail="Data upload not found")
    upload_storage_path(upload["stored_name"]).unlink(missing_ok=True)
    return {"status": "deleted", "upload_id": upload_id}


@app.get("/workspace/modules/{module_key}/operation-template")
def module_operation_template(module_key: str) -> dict[str, Any]:
    module = repository.get_module(module_key)
    if module is None:
        raise HTTPException(status_code=404, detail="Module not found")
    return build_operation_template(module)


@app.post("/workspace/modules/{module_key}/operations/ai-fill")
def module_operation_ai_fill(module_key: str, request: OperationAiFillRequest) -> dict[str, Any]:
    module = repository.get_module(module_key)
    if module is None:
        raise HTTPException(status_code=404, detail="Module not found")
    template = build_operation_template(module)
    operation = operation_definition(template, request.operation_type)
    if operation is None:
        raise HTTPException(status_code=400, detail="Unsupported operation type for this module")
    values = ai_fill_operation_values(
        module,
        template,
        request.operation_type,
        request.instruction,
        request.current_values,
        request.context,
    )
    return {
        "module_key": module_key,
        "operation_type": request.operation_type,
        "operation_label": operation["label"],
        "source": "local-operation-autofill",
        "values": values,
        "message": "AI已根据当前材料研发上下文补齐字段，提交后写入当前材料研发记录。",
    }


@app.post("/workspace/modules/{module_key}/operations")
def module_operation_submit(module_key: str, request: OperationSubmitRequest) -> dict[str, Any]:
    module = repository.get_module(module_key)
    if module is None:
        raise HTTPException(status_code=404, detail="Module not found")
    template = build_operation_template(module)
    operation = operation_definition(template, request.operation_type)
    if operation is None:
        raise HTTPException(status_code=400, detail="Unsupported operation type for this module")
    missing = missing_required_operation_fields(template, request.operation_type, request.values)
    if missing:
        labels = "、".join(field["label"] for field in missing)
        raise HTTPException(status_code=422, detail=f"Missing required operation fields: {labels}")
    record = repository.create_operation_record(
        module_key,
        request.operation_type,
        request.values,
        request.ai_generated,
        request.context.get("research_object"),
    )
    return {
        "status": "saved",
        "operation_label": operation["label"],
        "record": record,
        "message": f"{operation['label']}已保存，并可在当前页面最近办理记录中追踪。",
    }


@app.get("/research/projects")
def list_projects() -> list[dict[str, Any]]:
    return PROJECTS


@app.get("/research/materials")
def list_materials() -> list[dict[str, Any]]:
    return MATERIALS


@app.get("/research/materials/search")
def material_search(
    q: str = Query(default="", max_length=120),
    scope: Literal[
        "all",
        "material",
        "formula",
        "project",
        "sample",
        "batch",
        "characterization",
        "test",
    ] = "all",
    limit: int = Query(default=24, ge=1, le=50),
) -> dict[str, Any]:
    return search_material_entities(q.strip(), scope, limit)


@app.get("/research/material-objects/{object_id}/profile")
def material_profile(object_id: str) -> dict[str, Any]:
    profile = material_object_profile(object_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Material research object not found")
    return profile


@app.post("/research/material-objects/compare")
def material_compare(request: MaterialCompareRequest) -> dict[str, Any]:
    if len(set(request.object_ids)) != len(request.object_ids):
        raise HTTPException(status_code=400, detail="Material comparison requires 2 to 4 unique object ids")
    comparison = compare_material_objects(request.object_ids)
    if comparison is None:
        raise HTTPException(status_code=404, detail="One or more material research objects were not found")
    return comparison


@app.post("/assistant/chat")
async def ai_chat(request: ChatRequest) -> dict[str, Any]:
    return await MaterialAIClient().chat(request.message)


@app.get("/assistant/tools")
def ai_tools() -> dict[str, Any]:
    return registered_ai_tools()


@app.post("/assistant/tools/run")
def ai_tool_run(request: AiToolRunRequest) -> dict[str, Any]:
    result = run_registered_ai_tool(request.module_key, request.instruction, request.context)
    if result is None:
        raise HTTPException(status_code=404, detail="Module page data not found")
    return result


@app.post("/assistant/runs")
def agent_run(request: AgentRunRequest) -> dict[str, Any]:
    if repository.page_data(request.module_key) is None:
        raise HTTPException(status_code=404, detail="Module page data not found")

    agent_result = build_agent_response(
        request.module_key,
        request.instruction,
        request.context,
    )
    run = repository.create_agent_run(
        request.module_key,
        request.instruction,
        agent_result["intent"],
        agent_result,
    )
    drafts = [
        repository.create_agent_draft(
            run["run_id"],
            request.module_key,
            draft["type"],
            draft["title"],
            draft["payload"],
        )
        for draft in agent_result["drafts"]
    ]
    return {
        **agent_result,
        "run_id": run["run_id"],
        "drafts": drafts,
    }


@app.post("/assistant/drafts/{draft_id}/confirm")
def confirm_agent_draft(draft_id: str) -> dict[str, Any]:
    draft = repository.update_agent_draft_status(draft_id, "confirmed")
    if draft is None:
        raise HTTPException(status_code=404, detail="Agent draft not found")
    repository.append_confirmed_agent_result(draft["module_key"], draft)
    return {
        "status": "confirmed",
        "draft": draft,
        "message": "草稿已确认并写入业务页面记录。",
    }


@app.post("/assistant/drafts/{draft_id}/discard")
def discard_agent_draft(draft_id: str) -> dict[str, Any]:
    draft = repository.update_agent_draft_status(draft_id, "discarded")
    if draft is None:
        raise HTTPException(status_code=404, detail="Agent draft not found")
    return {
        "status": "discarded",
        "draft": draft,
        "message": "草稿已放弃，未写入业务页面记录。",
    }


@app.get("/workspace/screenshot-pages")
def screenshot_pages() -> list[dict[str, str]]:
    return repository.screenshot_pages()
