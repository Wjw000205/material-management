from __future__ import annotations

from collections import Counter
import hashlib
import math
from pathlib import Path
from datetime import date
import logging
from typing import Annotated, Any, Literal
from urllib.parse import quote

from fastapi import APIRouter, Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool

from .agent import build_agent_response, classify_agent_intent
from .tools import autofill_project
from .ai_client import MaterialAIClient
from .ai_tools import registered_ai_tools, run_registered_ai_tool
from .assistant_records import list_drafts, save_run, transition
from .auth import authenticate_user, require_session, revoke_session
from .business import (
    SCAN_KINDS, advance_stage, change_membership, create_object, history, list_objects, missing, object_for,
    project_of, stage_assessment, update_object, update_project,
)
from .business_models import (
    AdvanceStage, Batch, BusinessDate, Characterization, EvidenceLink, ExperimentPlan, Formula, ImportRequest, Material,
    Project, ProjectMember, ProjectUpdate, Review, ReviewDecision, Risk, RiskAssessment, RiskUpdate, Sample, Stage, Task, TaskUpdate,
)
from .business_operations import submit_operation
from .catalog import MATERIALS, PROJECTS
from .material_comparison import compare_material_objects
from .material_profile import material_object_profile
from .material_search import search_material_entities
from .object_views import business_profile, search_entities, suggest_evidence
from .operations import ai_fill_operation_values, build_operation_template, operation_definition
from .repository import StorageConfigurationError, audit, new_id, now, repository, uploads
from .testing_data import file_row, import_file, list_uploads, original_bytes, public_upload, remove_file, store_file, test_observations
from .upload_service import MAX_UPLOAD_BYTES, UploadValidationError, prepare_material_upload
from .workflow_models import (
    Budget, Notebook, NotebookRevision, ProcessFreeze, QualityRelease, ReportRequest, SamplePackage,
    ScheduleRequest, SignNote, Simulation, SimulationResult, Subscription, VersionedDecision,
)
from .workflow_services import build_report, change_extra, schedule
from .simulation import execute as execute_simulation

logger = logging.getLogger(__name__)
Create = Annotated[
    Project | Material | Formula | Batch | Sample | Characterization | Task | Risk | Review |
    EvidenceLink | ExperimentPlan | RiskAssessment | Budget | ProcessFreeze | QualityRelease | SamplePackage |
    Notebook | Simulation | Subscription, Field(discriminator="kind")
]


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)
    object_id: str | None = Field(default=None, max_length=80)


class ResearchContext(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    version: int | None = Field(default=None, ge=1, strict=True)


class AgentRunRequest(BaseModel):
    module_key: str = Field(min_length=1, max_length=128)
    instruction: str = Field(min_length=2, max_length=3000)
    context: dict[str, Any] = Field(default_factory=dict)
    object_id: str | None = Field(default=None, max_length=80)
    object_ids: list[str] = Field(default_factory=list, max_length=4)
    version: int | None = Field(default=None, ge=1)
    action: Literal["analyze", "task", "review", "new_project", "batch", "update_project"] = "analyze"
    batch_date: BusinessDate | None = None
    project_update: ProjectUpdate | None = None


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


app = FastAPI(title="新材料研发项目智能管理系统软件 V1.0", version="1.0.0")
private = APIRouter(dependencies=[Depends(require_session)])
Session = Annotated[dict, Depends(require_session)]


@app.middleware("http")
async def private_responses(request, call_next):
    response = await call_next(request)
    if request.url.path.startswith(("/auth/", "/research/", "/workspace/", "/testing/", "/assistant/")):
        response.headers["Cache-Control"] = "no-store"
    return response

Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=1_000_000)]


@app.exception_handler(StorageConfigurationError)
@app.exception_handler(SQLAlchemyError)
async def database_error(_, error):
    logger.error("Storage request failed: %s", type(error).__name__)
    return JSONResponse(status_code=503, content={"detail": "数据库操作未完成，请检查数据库状态后重试"})


@app.exception_handler(UploadValidationError)
async def upload_error(_, error):
    return JSONResponse(status_code=422, content={"detail": str(error)})


@app.get("/system/health")
@app.get("/system/ready")
def health():
    data = {"system": "new-material-rd-management", "data_source": repository.source,
            "persistent": not repository.demo}
    try:
        repository.ping()
    except (SQLAlchemyError, ValueError, RuntimeError) as error:
        logger.error("Database readiness check failed: %s", type(error).__name__)
        return JSONResponse(status_code=503, content={**data, "status": "unavailable", "ready": False})
    return {**data, "status": "ok", "ready": True}


@app.post("/auth/login")
def auth_login(request: LoginRequest):
    session = authenticate_user(request.username, request.password)
    if session is None:
        raise HTTPException(401, "账号或密码不正确")
    return session


@private.get("/auth/session")
def auth_session(session: Session):
    return {"authenticated": True, "user": session["user"], "expires_in": session["expires_in"]}


@private.post("/auth/logout", status_code=204)
def auth_logout(session: Session):
    revoke_session(session)
    return Response(status_code=204)


@private.get("/workspace/navigation")
def bootstrap():
    return repository.bootstrap()


@private.get("/workspace/modules")
def list_modules():
    return repository.list_modules()


@private.get("/workspace/modules/{module_key}/records")
def module_records(module_key: str):
    if repository.get_module(module_key) is None:
        raise missing()
    return repository.list_module_records(module_key)


@private.get("/workspace/modules/{module_key}/page-data")
def module_page_data(module_key: str, session: Session):
    page = repository.page_data(module_key)
    if page is None:
        raise missing()
    with repository.transaction() as conn:
        operation_kinds = {"operation", "legacy_operation"}
        confirmation_kinds = {"draft_confirmed", "legacy_confirmation"}
        page["operation_records"] = [row["data"] for row in history(
            conn, session["user"], module_key=module_key, limit=8, kinds=operation_kinds,
        )]
        page["agent_confirmed"] = [row["data"] for row in history(
            conn, session["user"], module_key=module_key, limit=12, kinds=confirmation_kinds,
        )]
    return page


@private.get("/workspace/modules/{module_key}/operation-template")
def module_operation_template(module_key: str):
    module = repository.get_module(module_key)
    if module is None:
        raise missing()
    return build_operation_template(module)


def _operation_template(module_key, operation_type):
    template = module_operation_template(module_key)
    operation = operation_definition(template, operation_type)
    if operation is None:
        raise HTTPException(400, "当前模块不支持该办理类型")
    return template, operation


@private.post("/workspace/modules/{module_key}/operations/ai-fill")
def module_operation_ai_fill(module_key: str, request: OperationAiFillRequest, session: Session):
    template, operation = _operation_template(module_key, request.operation_type)
    context = request.context if repository.demo else {}
    if not repository.demo:
        ref = _context_target(request.context)
        if ref:
            with repository.transaction() as conn:
                context["research_object"] = business_profile(conn, session["user"], ref.id)["object"]
    values = ai_fill_operation_values(repository.get_module(module_key), template, request.operation_type,
                                      request.instruction, request.current_values, context)
    return {"module_key": module_key, "operation_type": request.operation_type, "operation_label": operation["label"],
            "source": "local-operation-autofill", "values": values, "message": "已生成待复核表单建议"}


def _context_target(context):
    value = context.get("research_object")
    if value is None:
        return None
    try:
        return ResearchContext.model_validate(value)
    except ValueError as error:
        raise HTTPException(422, "research_object 需要有效的研发对象 ID 和版本") from error


@private.post("/workspace/modules/{module_key}/operations")
def module_operation_submit(module_key: str, request: OperationSubmitRequest, session: Session):
    template, operation = _operation_template(module_key, request.operation_type)
    _context_target(request.context)
    with repository.transaction() as conn:
        record = submit_operation(conn, session["user"], module_key, request, template, demo=repository.demo)
    return {"status": "saved", "operation_label": operation["label"], "record": record,
            "message": f"{operation['label']}已保存"}


@private.post("/research/objects", status_code=201)
def create_research_object(command: Create, session: Session):
    with repository.transaction() as conn:
        return create_object(conn, session["user"], command)


@private.get("/research/objects")
def research_objects(session: Session, kind: str | None = None, project_id: str | None = None,
                     parent_id: str | None = None, limit: Limit = 50, offset: Offset = 0):
    with repository.transaction() as conn:
        return list_objects(conn, session["user"], kind=kind, project_id=project_id, parent_id=parent_id,
                            limit=limit, offset=offset)


@private.get("/research/object-options")
def object_options(session: Session, kinds: list[str] = Query(min_length=1, max_length=7),
                   project_id: str | None = None, limit: Limit = 100, offset: Offset = 0):
    if not set(kinds) <= SCAN_KINDS:
        raise HTTPException(422, "请选择有效的研发对象类型")
    with repository.transaction() as conn:
        return list_objects(conn, session["user"], kinds=kinds, project_id=project_id,
                            options_only=True, limit=limit, offset=offset)


@private.get("/research/objects/{object_id}")
def research_object(object_id: str, session: Session):
    with repository.transaction() as conn:
        return object_for(conn, session["user"], object_id)


@private.put("/research/projects/{project_id}/members")
def project_member(project_id: str, command: ProjectMember, session: Session):
    with repository.transaction() as conn:
        return change_membership(conn, session["user"], project_id, command)


def _update(object_id, session, command):
    with repository.transaction() as conn:
        return update_object(conn, session["user"], object_id, command)


@private.patch("/research/tasks/{object_id}")
def update_task(object_id: str, command: TaskUpdate, session: Session):
    return _update(object_id, session, command)


@private.patch("/research/risks/{object_id}")
def update_risk(object_id: str, command: RiskUpdate, session: Session):
    return _update(object_id, session, command)


@private.patch("/research/reviews/{object_id}")
def decide_review(object_id: str, command: ReviewDecision, session: Session):
    return _update(object_id, session, command)


@private.get("/research/stage-assessments/{object_id}")
def assessment(object_id: str, session: Session, stage: Stage | None = None):
    with repository.transaction() as conn:
        user = session["user"]
        target = object_for(conn, user, object_id, kinds=SCAN_KINDS)
        project = object_for(conn, user, project_of(target))
        return stage_assessment(conn, user, target, stage or project["data"]["stage"])


@private.get("/research/history")
def research_history(session: Session, project_id: str | None = None, module_key: str | None = None,
                     kind: str | None = None, actor: str | None = None, object_id: str | None = None,
                     since: date | None = None, until: date | None = None, limit: Limit = 30, offset: Offset = 0):
    if since and until and since >= until:
        raise HTTPException(422, "办理历史的止日必须晚于起日")
    with repository.transaction() as conn:
        return history(conn, session["user"], project_id=project_id, module_key=module_key, kind=kind, actor=actor,
                       object_id=object_id, since=since.isoformat() if since else None,
                       until=until.isoformat() if until else None, limit=limit, offset=offset)


@private.get("/research/statistics")
def research_statistics(session: Session, project_id: str | None = None, kind: str | None = None,
                        since: date | None = None, until: date | None = None, status: str | None = None):
    with repository.transaction() as conn:
        rows = list_objects(conn, session["user"], project_id=project_id, kind=kind)
    population = [
        row for row in rows if
        (not since or row["created_at"][:10] >= since.isoformat()) and
        (not until or row["created_at"][:10] < until.isoformat()) and
        (not status or row["data"].get("status") == status or row["data"].get("approval") == status)
    ]
    return {
        "basis": "可见研发记录按 UTC 创建日期和当前状态统计",
        "total": len(population), "by_kind": dict(Counter(row["kind"] for row in population)),
        "by_date": dict(Counter(row["created_at"][:10] for row in population)),
    }


@private.get("/research/projects")
def list_projects(session: Session, limit: Limit = 50, offset: Offset = 0):
    rows = research_objects(session, kind="project", limit=limit, offset=offset)
    return [*rows, *PROJECTS] if repository.demo else rows


@private.get("/research/materials")
def list_materials(session: Session, limit: Limit = 50, offset: Offset = 0):
    rows = research_objects(session, kind="material", limit=limit, offset=offset)
    return [*rows, *MATERIALS] if repository.demo else rows


@private.get("/research/materials/search")
def material_search(
    session: Session, q: str = Query(default="", max_length=120),
    scope: Literal["all", "material", "formula", "project", "sample", "batch", "characterization", "test"] = "all",
    limit: int = Query(default=24, ge=1, le=50), project_id: str | None = None, offset: Offset = 0,
):
    with repository.transaction() as conn:
        entities = search_entities(conn, session["user"], project_id)
    if repository.demo and not project_id:
        from .material_search import build_material_search_index
        entities.extend(build_material_search_index())
    return search_material_entities(q.strip(), scope, limit, offset=offset, entities=entities, demo=repository.demo)


def _get_profile(conn, user, object_id):
    if repository.demo:
        profile = material_object_profile(object_id)
        if profile:
            return profile
    return business_profile(conn, user, object_id)


@private.get("/research/material-objects/{object_id}/profile")
def material_profile(object_id: str, session: Session):
    with repository.transaction() as conn:
        return _get_profile(conn, session["user"], object_id)


@private.get("/research/material-objects/{object_id}/suggested-evidence")
def evidence_suggestions(object_id: str, session: Session):
    with repository.transaction() as conn:
        return suggest_evidence(conn, session["user"], object_id)


@private.post("/research/material-objects/compare")
def material_compare(request: MaterialCompareRequest, session: Session):
    if len(set(request.object_ids)) != len(request.object_ids):
        raise HTTPException(400, "比较至少需要2个不同研发对象")
    with repository.transaction() as conn:
        profiles = [_get_profile(conn, session["user"], object_id) for object_id in request.object_ids]
        if any("project_id" in item["object"] for item in profiles) and repository.demo:
            if not all("project_id" in item["object"] for item in profiles):
                raise HTTPException(422, "演示对象与登记对象请分别比较")
        return compare_material_objects(request.object_ids, profiles=profiles)


@private.post("/testing/data-uploads", status_code=201)
async def create_data_upload(
    session: Session, file: UploadFile = File(...),
    material_object_id: str = Form(default="", max_length=80), sample_id: str = Form(default="", max_length=80),
    instrument: str = Form(default="", max_length=120), data_type: str = Form(default="通用测试数据", max_length=80),
):
    content = await file.read(MAX_UPLOAD_BYTES + 1)

    def persist():
        upload = prepare_material_upload(file.filename or "", file.content_type, content, {
            "material_object_id": material_object_id.strip(), "sample_id": sample_id.strip(),
            "instrument": instrument.strip(), "data_type": data_type.strip() or "通用测试数据",
        })
        with repository.transaction() as conn:
            return store_file(conn, session["user"], upload, content, demo=repository.demo)

    upload = await run_in_threadpool(persist)
    return {"status": "stored", "upload": upload, "message": "原文件和解析预览已保存"}


@private.get("/testing/data-uploads")
def list_data_uploads(session: Session, module_key: str = "data-import", limit: Limit = 20, offset: Offset = 0):
    with repository.transaction() as conn:
        total, items = list_uploads(conn, session["user"], limit, offset) if module_key == "data-import" else (0, [])
    return {"total": total, "uploads": items, "storage": repository.source}


@private.get("/testing/data-uploads/{upload_id}")
def get_data_upload(upload_id: str, session: Session):
    with repository.transaction() as conn:
        return public_upload(file_row(conn, session["user"], upload_id))


@private.get("/testing/data-uploads/{upload_id}/download")
def download_data_upload(upload_id: str, session: Session):
    with repository.transaction() as conn:
        row = file_row(conn, session["user"], upload_id, content=True)
        content = original_bytes(row)
    return Response(content, media_type="application/octet-stream", headers={
        "Content-Disposition": "attachment; filename*=UTF-8''" + quote(row["data"]["original_name"], safe=""),
        "X-Content-Type-Options": "nosniff",
    })


@private.delete("/testing/data-uploads/{upload_id}")
def delete_data_upload(upload_id: str, session: Session):
    with repository.transaction() as conn:
        remove_file(conn, session["user"], upload_id)
    return {"status": "deleted", "upload_id": upload_id}


@private.get("/testing/results/{test_id}")
def test_results(test_id: str, session: Session, limit: Limit = 100, offset: Offset = 0):
    with repository.transaction() as conn:
        test = object_for(conn, session["user"], test_id, kinds={"test"})
        return {"test_id": test_id, "version": test["version"], "total": test["data"]["valid_rows"],
                "rows": test_observations(conn, test_id, limit=limit, offset=offset)}


@private.post("/testing/data-uploads/{upload_id}/import-preview")
def preview_import(upload_id: str, command: ImportRequest, session: Session):
    with repository.transaction() as conn:
        return import_file(conn, session["user"], upload_id, command)


@private.post("/testing/data-uploads/{upload_id}/imports")
def confirm_import(upload_id: str, command: ImportRequest, session: Session):
    with repository.transaction() as conn:
        return import_file(conn, session["user"], upload_id, command, confirm=True)


def _reference(conn, user, object_id, version=None):
    if not object_id:
        return None
    target = object_for(conn, user, object_id, kinds=SCAN_KINDS)
    if version is not None and target["version"] != version:
        raise HTTPException(409, "研发对象版本已变化")
    return target


def _research_analysis(user, request):
    with repository.transaction() as conn:
        ref = _context_target(request.context)
        target = _reference(conn, user, request.object_id or (ref.id if ref else None),
                            request.version or (ref.version if ref else None))
        if request.object_ids:
            if not 2 <= len(set(request.object_ids)) == len(request.object_ids):
                raise HTTPException(422, "比较分析需要2到4个不同对象")
            profiles = [business_profile(conn, user, key) for key in request.object_ids]
            comparison = compare_material_objects(request.object_ids, profiles=profiles)
            if target is None:
                target = _reference(conn, user, request.object_ids[0])
            if target["id"] not in request.object_ids:
                raise HTTPException(422, "写回目标必须包含在比较对象组中")
            versions = [{"id": profile["object"]["id"], "version": profile["object"]["version"],
                         "project_id": profile["object"]["project_id"]}
                        for profile in profiles]
            return target, comparison, versions
        if target:
            return target, business_profile(conn, user, target["id"]), []
        rows = list_objects(conn, user)
        return None, {"count": len(rows), "by_kind": dict(Counter(row["kind"] for row in rows))}, []


@private.post("/assistant/chat")
async def ai_chat(request: ChatRequest, session: Session):
    user = session["user"]
    if repository.demo:
        result = await MaterialAIClient().chat(request.message)
        target = None
    else:
        context = AgentRunRequest(module_key="assistant", instruction=request.message, object_id=request.object_id)
        target, facts, _ = await run_in_threadpool(_research_analysis, user, context)
        result = {"tool": "research_facts", "answer": "已查询当前账户可见的研发事实。", "data": facts,
                  **await MaterialAIClient().explain(request.message, facts)}
    return await run_in_threadpool(_persist_run, user, "assistant", request.message, result, target)


@private.get("/assistant/tools")
def ai_tools():
    if repository.demo:
        return registered_ai_tools()
    return {"tools": [{"name": "research_facts", "description": "查询有权限的对象画像、比较与评审依据"}]}


@private.post("/assistant/tools/run")
def ai_tool_run(request: AgentRunRequest, session: Session):
    user = session["user"]
    if repository.demo:
        result = run_registered_ai_tool(request.module_key, request.instruction, request.context)
        if result is None:
            raise missing()
        return _persist_run(user, request.module_key, request.instruction, result, None)
    target, facts, versions = _research_analysis(user, request)
    result = {"tool": "research_facts", "answer": "已计算研发事实。", "data": facts,
              "mode": "deterministic"}
    return _persist_run(user, request.module_key, request.instruction, result, target, versions)


def _persist_run(user, module, instruction, result, target, versions=None):
    with repository.transaction() as conn:
        if target:
            _reference(conn, user, target["id"], target["version"])
        for version in versions or []:
            _reference(conn, user, version["id"], version["version"])
        return save_run(conn, user, module, instruction, result, target=target, versions=versions)


@private.post("/assistant/runs")
async def agent_run(request: AgentRunRequest, session: Session):
    module = request.module_key
    user = session["user"]
    if repository.get_module(module) is None:
        raise missing()
    target = None
    versions = []
    if repository.demo:
        result = build_agent_response(module, request.instruction, request.context)
    else:
        target, facts, versions = await run_in_threadpool(_research_analysis, user, request)
        result = {"intent": "comparison" if request.object_ids else "research_analysis",
                  "answer": "已查询当前对象与业务记录。", "data": facts, "drafts": [],
                  "tool_calls": [{"name": "research_facts", "status": "completed"}]}
        if user["role"] != "viewer":
            if not target and (request.action == "new_project" or
                               classify_agent_intent(request.instruction, module) == "form_fill"):
                fields = autofill_project(request.instruction)
                result["drafts"] = [{"type": "form_fill", "title": fields["project_name"],
                                     "payload": {"fields": fields, "writeback_target": "project-initiation"}}]
            elif target and len({ref["project_id"] for ref in versions}) <= 1:
                action = request.action if request.action in {"task", "review", "batch", "update_project"} else "analysis"
                titles = {"task": "任务", "review": "阶段评审", "analysis": "研发分析",
                          "batch": "试验批次", "update_project": "项目更新"}
                payload = {"description": request.instruction,
                           "writeback_target": {"task": "task-kanban", "review": "stage-review"}.get(action, module)}
                if action == "batch":
                    if target["kind"] != "formula" or not request.batch_date or request.object_ids:
                        raise HTTPException(422, "试验批次草稿需要单个配方版本和实际制备日期")
                    payload.update(produced_on=request.batch_date.isoformat(), writeback_target="batch-records")
                elif action == "update_project":
                    if target["kind"] != "project" or not request.project_update or request.object_ids:
                        raise HTTPException(422, "项目更新草稿需要单个项目和结构化项目字段")
                    if request.project_update.version != target["version"]:
                        raise HTTPException(409, "项目版本已变化")
                    payload["project_update"] = request.project_update.model_dump(mode="json")
                elif action == "review":
                    payload["stage"] = facts.get("gate_readiness", {}).get("stage_code")
                    if not payload["stage"]:
                        raise HTTPException(422, "阶段评审草稿需选择单个研发对象")
                elif action == "analysis":
                    payload["facts"] = facts
                result["drafts"] = [{"type": action, "title": f"{titles[action]} · {target['name']}"[:200],
                                     "payload": payload}]
        result.update(await MaterialAIClient().explain(request.instruction, facts))
    return await run_in_threadpool(_persist_run, user, module, request.instruction, result, target, versions)


@private.get("/assistant/drafts")
def fetch_drafts(session: Session, limit: Limit = 30, offset: Offset = 0,
                 status: Literal["pending", "confirmed", "discarded"] | None = None):
    with repository.transaction() as conn:
        return list_drafts(conn, session["user"], limit, offset, status)


@private.post("/assistant/drafts/{draft_id}/confirm")
def confirm_agent_draft(draft_id: str, session: Session):
    with repository.transaction() as conn:
        draft = transition(conn, session["user"], draft_id, "confirmed", demo=repository.demo)
    return {"status": "confirmed", "draft": draft, "message": "草稿已确认，办理结果已保存"}


@private.post("/assistant/drafts/{draft_id}/discard")
def discard_agent_draft(draft_id: str, session: Session):
    with repository.transaction() as conn:
        draft = transition(conn, session["user"], draft_id, "discarded", demo=repository.demo)
    return {"status": "discarded", "draft": draft, "message": "草稿已放弃"}


@private.get("/workspace/screenshot-pages")
def screenshot_pages():
    return repository.screenshot_pages()


@private.patch("/research/projects/{project_id}")
def modify_project(project_id: str, command: ProjectUpdate, session: Session):
    with repository.transaction() as conn:
        return update_project(conn, session["user"], project_id, command)


@private.post("/research/projects/{project_id}/advance")
def advance(project_id: str, command: AdvanceStage, session: Session):
    with repository.transaction() as conn:
        return advance_stage(conn, session["user"], project_id, command)


@private.get("/research/formulas/{formula_id}/versions")
def formula_versions(formula_id: str, session: Session):
    user = session["user"]
    with repository.transaction() as conn:
        selected = object_for(conn, user, formula_id, kinds={"formula"})
        versions = sorted((item for item in list_objects(conn, user, kind="formula", parent_id=selected["parent_id"])
                           if item["data"]["recipe"] == selected["data"]["recipe"]),
                          key=lambda item: item["data"]["revision"])
        previous = {}
        result = []
        for item in versions:
            composition = item["data"]["composition"]
            changes = {key: {"from": previous.get(key), "to": composition.get(key)}
                       for key in previous.keys() | composition.keys() if previous.get(key) != composition.get(key)}
            references = list_objects(conn, user, parent_id=item["id"])
            result.append({**item, "composition_diff": changes, "reference_ids": [row["id"] for row in references]})
            previous = composition
        return result


@private.get("/research/experiment-plans/{plan_id}/results")
def experiment_results(plan_id: str, session: Session):
    user = session["user"]
    with repository.transaction() as conn:
        plan = object_for(conn, user, plan_id, kinds={"experiment_plan"})
        groups = []
        for combination in plan["data"]["combinations"]:
            tests = list_objects(conn, user, kind="test", parent_id=combination["sample_id"])
            readings = {}
            for test in tests:
                for metric in test["data"]["metrics"]:
                    key = (metric["name"], metric["unit"], metric["condition"])
                    readings.setdefault(key, []).append({"test_id": test["id"], "version": test["version"],
                                                         "value": metric["value"]})
            groups.append({**combination, "tests": len(tests), "means": [
                {"name": name, "unit": unit, "condition": condition, "sources": values,
                 "value": math.fsum(item["value"] / len(values) for item in values)}
                for (name, unit, condition), values in readings.items()
            ]})
        return {"plan_id": plan_id, "version": plan["version"], "rule_version": "mean-per-combination-v1",
                "completed": sum(bool(group["tests"]) for group in groups), "combinations": groups}


@private.post("/research/schedules", status_code=201)
def create_schedule(command: ScheduleRequest, session: Session):
    with repository.transaction() as conn:
        return schedule(conn, session["user"], command)


@private.post("/research/reports", status_code=201)
def create_report(command: ReportRequest, session: Session):
    with repository.transaction() as conn:
        return build_report(conn, session["user"], command)


@private.patch("/research/budgets/{key}")
def decide_budget(key: str, command: VersionedDecision, session: Session):
    with repository.transaction() as conn:
        return change_extra(conn, session["user"], key, "budget_request", command)


@private.patch("/research/lab-notes/{key}")
def revise_note(key: str, command: NotebookRevision, session: Session):
    with repository.transaction() as conn:
        return change_extra(conn, session["user"], key, "lab_note", command)


@private.post("/research/lab-notes/{key}/sign")
def sign_note(key: str, command: SignNote, session: Session):
    with repository.transaction() as conn:
        return change_extra(conn, session["user"], key, "lab_note", command)


@private.patch("/research/simulations/{key}")
def record_simulation(key: str, command: SimulationResult, session: Session):
    with repository.transaction() as conn:
        return change_extra(conn, session["user"], key, "simulation", command)


@private.post("/research/simulations/{key}/engine/{action}")
def simulation_engine(key: str, action: Literal["submit", "poll"], session: Session):
    with repository.transaction() as conn:
        return execute_simulation(conn, session["user"], key, action)


@private.post("/testing/attachments", status_code=201)
async def attach(session: Session, object_id: str = Form(max_length=80), file: UploadFile = File(...)):
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not 0 < len(content) <= MAX_UPLOAD_BYTES:
        raise HTTPException(422, "附件不可为空，且大小不超过10MB")
    basename = Path((file.filename or "").replace("\\", "/")).name.strip()
    if not basename or len(basename) > 180 or any(ord(char) < 32 for char in basename):
        raise HTTPException(422, "文件名称无效")

    def persist():
        user = session["user"]
        file_id = new_id("att")
        stamp = now()
        with repository.transaction() as conn:
            target = object_for(conn, user, object_id, write=True)
            data = {"upload_id": file_id, "original_name": basename, "size_bytes": len(content),
                    "sha256": hashlib.sha256(content).hexdigest(), "created_at": stamp,
                    "module_key": "attachments", "bound_object_id": target["id"],
                    "sample_id": target["id"] if target["kind"] == "sample" else None, "status": "stored"}
            conn.execute(uploads.insert().values(id=file_id, owner=user["username"],
                         project_id=project_of(target), created_at=stamp, data=data, content=content))
            audit(conn, "attachment", user["username"], data, project_id=project_of(target), object_id=target["id"])
            return data

    return await run_in_threadpool(persist)


app.include_router(private)
