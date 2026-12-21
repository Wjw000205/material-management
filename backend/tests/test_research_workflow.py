from concurrent.futures import ThreadPoolExecutor
import importlib
import os
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import make_url

from app.auth import hash_password
from app.business_models import STAGE_BY_LABEL
from app.main import app
from app.repository import MaterialRepository, accounts, events, objects, sessions, uploads
from app.tools import compare_materials
from app.upload_service import UploadValidationError, prepare_material_upload

main = importlib.import_module("app.main")
auth = importlib.import_module("app.auth")


@pytest.fixture
def database(tmp_path, monkeypatch):
    configured = os.getenv("MATERIAL_TEST_MYSQL_URL")
    server = None
    if configured:
        url = make_url(configured)
        name = "material_test_" + uuid4().hex
        server = create_engine(url.set(database=None))
        with server.begin() as conn:
            conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
        engine = create_engine(url.set(database=name), pool_pre_ping=True)
    else:
        engine = create_engine(f"sqlite:///{(tmp_path / 'rd.sqlite3').as_posix()}")
    try:
        yield engine
    finally:
        engine.dispose()
        if server is not None:
            with server.begin() as conn:
                conn.execute(text(f"DROP DATABASE `{name}`"))
            server.dispose()


def connect(monkeypatch, database):
    store = MaterialRepository(engine=database, demo=False)
    monkeypatch.setattr(main, "repository", store)
    monkeypatch.setattr(auth, "repository", store)
    return store


@pytest.fixture
def api(database, monkeypatch):
    repo = connect(monkeypatch, database)
    with repo.transaction() as conn:
        hashed = hash_password("test-user-password")
        conn.execute(accounts.insert(), [
            {"username": name, "password_hash": hashed, "name": name, "role": role}
            for name, role in [("root-test", "admin"), ("rd-test", "researcher"), ("viewer-test", "viewer")]
        ])
    return TestClient(app)


def login(api, username):
    response = api.post("/auth/login", json={"username": username, "password": "test-user-password"})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['token']}"}


def create(api, headers, kind, name, **data):
    response = api.post("/research/objects", headers=headers, json={"kind": kind, "name": name, **data})
    assert response.status_code == 201, response.text
    return response.json()["id"]


def lineage(api, admin):
    pid = create(api, admin, "project", "项目七", family="氧化物", stage="pilot",
                 targets=[{"name": "电导率", "unit": "mS/cm", "operator": "ge", "value": 10}])
    mid = create(api, admin, "material", "材料七", parent_id=pid, family="氧化物",
                 description="锂挥发与晶界阻抗偏高")
    fid = create(api, admin, "formula", "测试配比", parent_id=mid, recipe="氧化物", revision=1,
                 composition={"Li": 7, "La": 3, "Zr": 2})
    batches = [create(api, admin, "batch", f"氧化物小试批次 00{index}", parent_id=fid, produced_on="2026-11-26")
               for index in range(2)]
    samples = [create(api, admin, "sample", f"氧化物样品 00{index}", parent_id=batch)
               for index, batch in enumerate(batches)]
    return pid, mid, fid, batches, samples


def upload_csv(api, headers, sample="", data=b"x,y,note\n1,10,A\n2,,B\n10,30,C"):
    response = api.post("/testing/data-uploads", headers=headers,
                        files={"file": ("data.csv", data, "text/csv")}, data={"sample_id": sample})
    assert response.status_code == 201, response.text
    return response.json()["upload"]


def mapping(sid):
    return {"name": "电导测试", "sample_id": sid, "x_column": "x", "metrics": [
        {"name": "电导率", "column": "y", "source_unit": "mS/cm", "unit": "mS/cm", "required": False},
        {"name": "追踪值", "column": "ref", "source_unit": "1", "unit": "1"},
    ]}


def test_full_workflow_mysql_or_sqlite(api, database, monkeypatch):
    admin = login(api, "root-test")
    pid, mid, fid, batches, samples = lineage(api, admin)
    receipts = []
    for i, sid in enumerate(samples):
        data = f"x,y,ref\n1,{10 + i},1\n2,,2\n10,30,3".encode()
        upload = upload_csv(api, admin, sid, data)
        base = f"/testing/data-uploads/{upload['upload_id']}"
        assert api.get(base + "/download", headers=admin).content == data
        preview = api.post(base + "/import-preview", json=mapping(sid), headers=admin)
        assert preview.json()["valid_rows"] == 3
        response = api.post(base + "/imports", json=mapping(sid), headers=admin)
        assert response.status_code == 200, response.text
        receipt = response.json()
        assert api.post(base + "/imports", json=mapping(sid), headers=admin).json() == receipt
        assert api.delete(base, headers=admin).status_code == 409
        receipts.append(receipt["test_id"])
        observations = api.get(f"/testing/results/{receipt['test_id']}", headers=admin,
                               params={"limit": 1, "offset": 1}).json()
        assert observations["total"] == 3 and observations["rows"][0]["values"]["y"] is None
    result = api.get("/research/materials/search", params={"q": samples[0]}, headers=admin).json()
    assert result["results"][0]["id"] == samples[0]
    profile_path = f"/research/material-objects/{batches[0]}/profile"
    profile = api.get(profile_path, headers=admin).json()
    assert [item["id"] for item in profile["evidence"]] == [receipts[0]]
    assert profile["composition"][fid] == {"Li": 7, "La": 3, "Zr": 2}
    assert any(metric["value"] == 20 and metric["source_id"] == receipts[0] for metric in profile["properties"])
    assert all(metric["label"] != "负责人" for metric in profile["properties"])
    assert profile["gate_readiness"]["risk_status"] == "待评估"
    suggestions_url = f"/research/material-objects/{batches[0]}/suggested-evidence"
    assert receipts[1] in [item["id"] for item in api.get(suggestions_url, headers=admin).json()]
    link = create(api, admin, "evidence_link", "跨批参考", parent_id=batches[0], target_id=receipts[1],
                  description="仅作参照")
    linked = api.get(profile_path, headers=admin).json()
    assert linked["evidence_links"][0]["id"] == link
    assert api.get(suggestions_url, headers=admin).json() == []
    assert [item["id"] for item in linked["evidence"]] == [receipts[0]]
    keys = {"object_ids": samples}
    compared = api.post("/research/material-objects/compare", json=keys, headers=admin).json()
    row = next(item for item in compared["property_matrix"] if item["metric"] == "电导率")
    assert row["sources"][samples[0]][0]["value"] == 20
    result = api.post("/assistant/tools/run", headers=admin, json={
        **keys, "module_key": "overview", "instruction": "比较样品",
    })
    assert result.json()["data"] == compared

    risk = create(api, admin, "risk", "无异常说明与真实风险字段独立", parent_id=samples[0], severity="low")
    for version, status in enumerate(["mitigating", "review", "closed"], start=1):
        response = api.patch(f"/research/risks/{risk}", headers=admin, json={
            "version": version, "status": status, "measure": "低温达标",
            "evidence_id": receipts[0] if status == "closed" else None,
        })
        assert response.status_code == 200, response.text
    review = create(api, admin, "review", "小试评审", parent_id=pid, stage="pilot")
    decision = api.patch(f"/research/reviews/{review}", headers=admin,
                         json={"version": 1, "decision": "approved", "rationale": "证据校验通过"})
    assert decision.status_code == 200, decision.text
    stage = api.get(f"/research/stage-assessments/{pid}", headers=admin).json()
    assert sorted(stage["valid_evidence_ids"]) == sorted(receipts)
    assert stage["open_risk_ids"] == [] and stage["approvals"][0]["current"]
    assert stage["targets"][0]["met"]
    assert api.get("/research/history", headers=admin, params={"kind": "import", "limit": 1, "offset": 1}).json()[0]["actor"] == "root-test"

    database.dispose()
    connect(monkeypatch, database)
    assert api.get("/system/ready").json()["persistent"] is True
    assert api.get(profile_path, headers=admin).json()["evidence"] == linked["evidence"]
    assert api.get(f"/research/objects/{mid}", headers=admin).status_code == 200
    assert api.get(f"/research/stage-assessments/{pid}", headers=admin).json() == stage


def test_scopes_auth_and_concurrent_draft(api, database, monkeypatch):
    assert api.get("/research/objects").status_code == 401
    admin = login(api, "root-test")
    researcher = login(api, "rd-test")
    viewer = login(api, "viewer-test")
    pid, _, _, _, samples = lineage(api, admin)
    private_file = upload_csv(api, admin, samples[0])
    base = "/testing/data-uploads/" + private_file["upload_id"]
    assert api.get(base + "/download", headers=researcher).status_code == 404
    assert api.delete(base, headers=researcher).status_code == 404
    assert api.get(f"/research/objects/{pid}", headers=researcher).status_code == 404
    endpoint = f"/research/projects/{pid}/members"
    assert api.put(endpoint, headers=admin, json={"username": "viewer-test", "role": "viewer"}).status_code == 200
    assert api.get(base + "/download", headers=viewer).status_code == 200
    assert api.delete(base, headers=viewer).status_code == 403
    assert api.put(endpoint, headers=researcher, json={"username": "rd-test", "role": "editor"}).status_code == 403
    result = api.post("/assistant/runs", headers=admin, json={
        "module_key": "task-kanban", "action": "task", "object_id": pid, "version": 1, "instruction": "安排校验任务",
    })
    assert result.status_code == 200, result.text
    draft = result.json()["drafts"][0]
    url = f"/assistant/drafts/{draft['draft_id']}"
    assert api.post(url + "/confirm", headers=researcher).status_code == 404
    assert api.post(url + "/confirm", headers=viewer).status_code == 403
    real_audit = importlib.import_module("app.assistant_records").audit

    def fail_after_business(conn, kind, *args, **kwargs):
        if kind == "draft_confirmed":
            from sqlalchemy.exc import SQLAlchemyError
            raise SQLAlchemyError("injected rollback")
        return real_audit(conn, kind, *args, **kwargs)

    draft_store = importlib.import_module("app.assistant_records")
    with monkeypatch.context() as patch:
        patch.setattr(draft_store, "audit", fail_after_business)
        assert api.post(url + "/confirm", headers=admin).status_code == 503
    assert api.get("/assistant/drafts", headers=admin).json()[0]["status"] == "pending"
    assert api.get("/research/objects", headers=admin, params={"kind": "task"}).json() == []
    if database.dialect.name == "mysql":
        with ThreadPoolExecutor(max_workers=2) as executor:
            responses = list(executor.map(lambda _: api.post(url + "/confirm", headers=admin), range(2)))
    else:
        responses = [api.post(url + "/confirm", headers=admin), api.post(url + "/confirm", headers=admin)]
    assert [res.status_code for res in responses] == [200, 200], [res.text for res in responses]
    assert responses[0].json() == responses[1].json()
    assert api.post(url + "/discard", headers=admin).status_code == 409
    assert len(api.get("/research/objects", headers=admin, params={"kind": "task"}).json()) == 1
    assert api.post("/auth/logout", headers=admin).status_code == 204
    assert api.get(base + "/download", headers=admin).status_code == 401
    with database.begin() as conn:
        conn.execute(sessions.update().values(expires_at=1))
    assert api.get("/auth/session", headers=researcher).status_code == 401


def test_file_atomicity_and_bad_database(api, monkeypatch):
    admin = login(api, "root-test")
    testing = importlib.import_module("app.testing_data")
    real_audit = testing.audit

    def fail(*args, **kwargs):
        from sqlalchemy.exc import SQLAlchemyError
        raise SQLAlchemyError("injected rollback")

    with monkeypatch.context() as patch:
        patch.setattr(testing, "audit", fail)
        assert api.post("/testing/data-uploads", headers=admin, files={"file": ("x.csv", b"x,y\n1,2")}).status_code == 503
    assert api.get("/testing/data-uploads", headers=admin).json()["uploads"] == []
    assert testing.audit is real_audit
    upload = upload_csv(api, admin)
    url = "/testing/data-uploads/" + upload["upload_id"]
    with monkeypatch.context() as patch:
        patch.setattr(testing, "audit", fail)
        assert api.delete(url, headers=admin).status_code == 503
    assert api.get(url + "/download", headers=admin).status_code == 200

    engine = create_engine("mysql+pymysql://127.0.0.1:1/unused", connect_args={"connect_timeout": 1})
    connect(monkeypatch, engine)
    assert api.get("/system/health").status_code == 503
    assert api.get("/system/ready").json()["ready"] is False
    assert api.post("/research/objects", headers=admin, json={
        "kind": "project", "name": "不会提交", "family": "材料",
    }).status_code == 503


def test_migration_preserves_legacy_confirmation(database, monkeypatch, tmp_path):
    import json
    store_module = importlib.import_module("app.repository")
    seed = json.loads(store_module.SEED_PATH.read_text(encoding="utf-8"))
    with database.begin() as conn:
        conn.execute(text("CREATE TABLE page_data (module_key VARCHAR(128), payload JSON)"))
        conn.execute(text("INSERT INTO page_data VALUES (:module, :payload)"), {
            "module": "overview", "payload": '{"agent_confirmed":[{"draft_id":"draft_legacy","status":"confirmed","payload":{"evidence":"preserved"}}]}',
        })
    first = connect(monkeypatch, database)
    first.ping()
    changed = tmp_path / "new_seed.json"
    changed.write_text(json.dumps({**seed, "version": "updated-test-fixture"}), encoding="utf-8")
    monkeypatch.setattr(store_module, "SEED_PATH", changed)
    second = connect(monkeypatch, database)
    assert second._seed["version"] == "updated-test-fixture"
    with second.transaction() as conn:
        rows = conn.execute(select(events).where(events.c.kind == "legacy_confirmation")).mappings().all()
        assert len(rows) == 1
        assert rows[0]["data"]["payload"] == {"evidence": "preserved"}
        assert rows[0]["actor"] == "__legacy__"


def test_parser_and_scoring_regressions():
    def parse(data):
        return prepare_material_upload("data.csv", "text/csv", data, {})

    result = parse(b"x,y\n1,10\n2,\n10,30")
    assert result["columns"][1]["statistics"] == {"count": 2, "missing_count": 1, "min": 10, "max": 30, "mean": 20}
    assert parse(b"y\n10\n\n30")["columns"][0]["statistics"]["missing_count"] == 1
    sampled_gap = parse(("x,y\n" + "\n".join(f"{i},{i if i != 1 else ''}" for i in range(200))).encode())
    assert any(sampled_gap["chart"]["series"][0]["break_before"])
    duplicates = parse(b"a,a,a_2\n1,2,3")
    assert [column["original_header"] for column in duplicates["columns"]] == ["a", "a", "a_2"]
    assert list(duplicates["preview"][0].values()) == ["1", "2", "3"]
    assert len(set(duplicates["preview"][0])) == 3
    full = parse(("x,y\n" + "\n".join(f"{i},{i}" for i in range(1, 5002))).encode())
    assert full["columns"][1]["statistics"]["mean"] == 2501
    assert full["chart_row_count"] <= 60 and full["import_limit_error"].startswith("第5002行")
    assert parse(b"x,y\n" + b"a" * 140_000 + b",3")["preview"][0]["x"] == "a" * 240
    assert parse("频率,温度\n1,20".encode("gb18030"))["encoding"] == "gb18030"
    for data, msg in ((b"", "为空"), (b"x,y\n1", "第2行"), (b'x,y\n"1,2', "CSV格式错误"),
                      (b"x," * 32 + b"x\n1", "第33列"), (b"x\n" + b"1" * (256 * 1024 + 1), "第2行第1列")):
        with pytest.raises(UploadValidationError, match=msg):
            parse(data)
    compared = compare_materials([{"name": "A", "x": 100}, {"name": "B", "x": 200}, {"name": "C"}], {"x": 0.4})
    rows = {item["name"]: item for item in compared["matrix"]}
    assert rows["A"]["score"] == 0 and rows["B"]["score"] == 100 and rows["C"]["score"] is None
    assert rows["C"]["coverage"] == 0 and rows["A"]["risk_status"] == "待评估"
    tied = compare_materials([{"name": "A", "cost": 100}, {"name": "B", "cost": 100}], {"cost": 1})
    assert tied["tied"] == ["A", "B"] and tied["matrix"][0]["score"] == 50
    assert list(STAGE_BY_LABEL.values()) == ["concept", "formula", "pilot", "scaleup"]
    from app.material_profile import _gate_profile, _is_risk_status, _metric_parts

    assert [_gate_profile(stage)[0] for stage in STAGE_BY_LABEL] == [
        "concept-proof", "formula-freeze", "lab-validation", "pilot-entry",
    ]
    assert not any(_is_risk_status(status) for status in ["风险已关闭", "无异常", "低温达标"])
    for text_value in ["Li:La:Zr=7:3:2", "负责人陈工", "锂挥发与晶界阻抗偏高"]:
        assert _metric_parts(text_value, "指标") is None


def test_constraints_and_scalar_validation(api):
    admin = login(api, "root-test")
    _, _, fid, _, _ = lineage(api, admin)
    payload = {"kind": "experiment_plan", "name": "约束DOE", "parent_id": fid, "date": "2026-11-26",
               "factors": [{"name": "温度", "unit": "℃", "levels": [500, 600, 700]},
                           {"name": "添加剂", "unit": "%", "levels": [0.1, 0.2, 0.3]}],
               "constraints": [{"factor": "温度", "operator": "le", "value": 600, "unit": "℃"},
                               {"factor": "添加剂", "operator": "le", "value": 0.2, "unit": "%"}]}
    result = api.post("/research/objects", json=payload, headers=admin)
    assert result.status_code == 201, result.text
    combos = result.json()["data"]["combinations"]
    assert len(combos) == 4
    assert all(item["factors"]["温度"] <= 600 and item["factors"]["添加剂"] <= 0.2 for item in combos)
    payload["constraints"] = []
    payload["constraints_text"] = "温度 ≤ 600℃、添加剂 ≤ 0.2%"
    textual = api.post("/research/objects", json=payload, headers=admin)
    assert textual.status_code == 201 and len(textual.json()["data"]["combinations"]) == 4
    results = api.get(f"/research/experiment-plans/{textual.json()['id']}/results", headers=admin).json()
    assert results["completed"] == 0 and len(results["combinations"]) == 4
    payload["constraints_text"] = "温度 ≤ 400℃、添加剂 ≤ 0.2%"
    invalid = api.post("/research/objects", json=payload, headers=admin)
    assert invalid.status_code == 422 and "温度" in invalid.json()["detail"]
    for value in (None, [], {}):
        response = api.post("/workspace/modules/project-initiation/operations", headers=admin, json={
            "operation_type": "project_declare", "values": {"project_name": value},
        })
        assert response.status_code == 422
        assert any(item["loc"] == ["values", "project_name"] for item in response.json()["detail"])


def test_additional_workflows(api, database, monkeypatch):
    import hashlib
    import io
    import json
    from zipfile import ZipFile

    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from app.report_scheduler import run_due

    admin = login(api, "root-test")
    pid, _, fid, _, samples = lineage(api, admin)
    sample = samples[0]
    attached = api.post("/testing/attachments", headers=admin, data={"object_id": sample},
                        files={"file": ("result.txt", b"actual result")})
    assert attached.status_code == 201, attached.text
    file_id = attached.json()["upload_id"]
    assert api.get("/testing/data-uploads", headers=admin).json()["uploads"] == []

    note = create(api, admin, "lab_note", "原始实验记录", parent_id=sample,
                  steps=["称量", "烧结"], file_ids=[file_id])
    revision = api.patch(f"/research/lab-notes/{note}", headers=admin,
                         json={"version": 1, "steps": ["称量", "烧结", "冷却"]})
    assert revision.status_code == 200, revision.text
    signed = api.post(f"/research/lab-notes/{note}/sign", headers=admin, json={"version": 2})
    assert signed.json()["data"]["signed_content_version"] == 2
    assert api.patch(f"/research/lab-notes/{note}", headers=admin, json={
        "version": 3, "steps": ["不应覆盖已签记录"],
    }).status_code == 409
    assert api.delete(f"/testing/data-uploads/{file_id}", headers=admin).status_code == 409

    case = create(api, admin, "simulation", "人工仿真", parent_id=sample,
                  parameters=[{"name": "温度", "unit": "℃", "value": 600}])
    simulation = api.patch(f"/research/simulations/{case}", headers=admin,
                           json={"version": 1, "status": "completed", "result_file_id": file_id, "log": "完成并保存结果"})
    assert simulation.status_code == 200 and simulation.json()["data"]["result_file_id"] == file_id
    create(api, admin, "process_freeze", "温度冻结", parent_id=fid,
           parameters=[{"name": "温度", "unit": "℃", "value": 600}])
    create(api, admin, "sample_package", "交付样品", parent_id=pid, sample_ids=[sample], file_ids=[file_id])
    budget = create(api, admin, "budget_request", "仪器预算", parent_id=pid,
                    amount_minor=180000, currency="CNY", description="采购耗材")
    for version, decision in enumerate(["approved", "adopted"], start=1):
        received = api.patch(f"/research/budgets/{budget}", headers=admin,
                             json={"version": version, "decision": decision, "rationale": "核验预算"})
        assert received.status_code == 200, received.text
    assert received.json()["data"]["baseline_revision"] == 1

    tasks = [create(api, admin, "task", name, parent_id=pid, assignee="root-test") for name in ("制样", "测试")]
    request = {
        "project_id": pid,
        "tasks": [{"task_id": task, "version": 1, "equipment": "EIS-3", "duration_minutes": 60,
                   "dependencies": tasks[:index]} for index, task in enumerate(tasks)],
        "availability": [{"resource": name, "windows": [{"start": "2026-11-26T09:00:00+08:00",
                          "end": "2026-11-26T12:00:00+08:00"}]} for name in ("root-test", "EIS-3")],
        "occupied": [{"resource": "EIS-3", "windows": [{"start": "2026-11-26T09:00:00+08:00",
                      "end": "2026-11-26T10:00:00+08:00"}]}],
    }
    response = api.post("/research/schedules", headers=admin, json=request)
    assert response.status_code == 201, response.text
    first, second = (item["data"]["schedule"] for item in response.json())
    assert first["start"] == "2026-11-26T02:00:00+00:00" and second["start"] == first["end"]
    assert api.post("/research/schedules", headers=admin, json=request).status_code == 409

    secret = b"encryption-test-only"
    response = api.post("/research/reports", headers=admin, json={
        "project_id": pid, "mode": "export", "object_ids": [note], "redact": True,
        "watermark": "研发验证", "password": secret.decode(),
    })
    assert response.status_code == 201, response.text
    key = response.json()["data"]["source_file_id"]
    packed = api.get(f"/testing/data-uploads/{key}/download", headers=admin).content
    assert packed.startswith(b"NMEXP1")
    key = hashlib.scrypt(secret, salt=packed[6:22], n=2**15, r=8, p=1, dklen=32, maxmem=64 * 1024 * 1024)
    archive = AESGCM(key).decrypt(packed[22:34], packed[34:], b"NMEXP1")
    with ZipFile(io.BytesIO(archive)) as zip_file:
        assert "研发验证" in zip_file.read("report.html").decode()
        report = json.loads(zip_file.read("records.json"))
        assert report["records"][0]["id"] == note and "data" not in report["records"][0]

    subscribe = create(api, admin, "report_subscription", "日报", parent_id=pid, interval_days=1, recipients=["root-test"])
    assert run_due(main.repository) == {"generated": 1, "failed": 0, "skipped": 0}
    assert run_due(main.repository) == {"generated": 0, "failed": 0, "skipped": 1}
    subscription = api.get(f"/research/objects/{subscribe}", headers=admin).json()
    assert subscription["data"]["last_run"] == "generated"


    for key, value in {
        "NEW_MATERIAL_REPORT_EMAIL": "1", "NEW_MATERIAL_SMTP_HOST": "mail.invalid",
        "NEW_MATERIAL_SMTP_FROM": "reports@example.invalid",
        "NEW_MATERIAL_SMTP_RECIPIENTS": '{"root-test":"engineer@example.invalid"}',
        "NEW_MATERIAL_REPORT_PUBLIC_URL": "https://material.example.invalid",
    }.items():
        monkeypatch.setenv(key, value)
    scheduler = importlib.import_module("app.report_scheduler")
    sent = []

    def capture(settings, artifact_id, recipients):
        sent.append((artifact_id, recipients))
        return "sent"

    monkeypatch.setattr(scheduler, "send_report_notice", capture)
    assert run_due(main.repository, send_email=True)["email"]["sent"] == 1
    assert run_due(main.repository, send_email=True)["email"]["sent"] == 0
    assert sent == [(subscription["data"]["last_artifact_id"], ["root-test"])]


def test_assistant_provider_typed_result(api, monkeypatch):
    import httpx

    admin = login(api, "root-test")
    project = create(api, admin, "project", "真实范围", family="氧化物")
    monkeypatch.setenv("MATERIAL_AI_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-openai-model")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://openai.example.invalid/v1")
    monkeypatch.setenv("RUIKON_API_KEY", "different-unselected-key")
    monkeypatch.setenv("RUIKON_BASE_URL", "https://ruikon.example.invalid/v1")
    calls = []

    class Model:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *exception):
            return None

        async def post(self, url, *, json, headers):
            calls.append((url, json, headers))
            from json import dumps
            content = dumps({"summary": "业务事实已查询", "suggested_actions": ["核对证据"], "limitations": []})
            if len(calls) > 1:
                content = "invalid response"
            return httpx.Response(200, json={"choices": [{"message": {"content": content}}]},
                                  request=httpx.Request("POST", url))

    provider = importlib.import_module("app.ai_client")
    monkeypatch.setattr(provider.httpx, "AsyncClient", lambda **kwargs: Model())
    body = {"module_key": "overview", "instruction": "核对当前项目", "object_id": project}
    response = api.post("/assistant/runs", json=body, headers=admin)
    assert response.json()["mode"] == "model_explanation"
    assert response.json()["model_analysis"]["suggested_actions"] == ["核对证据"]
    url, payload, headers = calls[0]
    assert url.startswith("https://openai.example.invalid/")
    assert headers["Authorization"] == "Bearer test-openai-key"
    assert [message["role"] for message in payload["messages"]] == ["system", "user"]
    failure = api.post("/assistant/runs", json=body, headers=admin).json()
    assert failure["mode"] == "deterministic" and failure["error"] == "ValidationError"

def test_project_search_pages_are_scoped_and_stable(api):
    admin = login(api, "root-test")
    pid, _, _, _, samples = lineage(api, admin)
    path = "/research/materials/search"
    params = {"project_id": pid, "scope": "sample", "limit": 1}
    pages = [api.get(path, headers=admin, params={**params, "offset": i}).json() for i in range(3)]
    assert [page["total"] for page in pages] == [2, 2, 2]
    assert [row["id"] for page in pages for row in page["results"]] == samples
    assert api.get(path, headers=login(api, "rd-test"), params=params).status_code == 404

def test_history_exclusive_end_date(api):
    admin = login(api, "root-test")
    pid, *_ = lineage(api, admin)
    path = "/research/history"
    params = {"project_id": pid}
    day = api.get(path, headers=admin, params=params).json()[0]["created_at"][:10]
    assert api.get(path, headers=admin, params={**params, "since": day}).json()
    assert api.get(path, headers=admin, params={**params, "until": day}).json() == []
    for start in (day, "9999-12-31"):
        assert api.get(path, headers=admin, params={"since": start, "until": day}).status_code == 422

def test_draft_status_filter_respects_visibility_and_paging(api):
    admin = login(api, "root-test")
    pid, *_ = lineage(api, admin)
    payload = {"module_key": "task-kanban", "action": "task", "object_id": pid,
               "version": 1, "instruction": "安排校验任务"}
    ids = sorted(api.post("/assistant/runs", headers=admin, json=payload).json()["drafts"][0]["draft_id"]
                 for _ in range(2))
    path = "/assistant/drafts"
    assert api.post(f"{path}/{ids[0]}/discard", headers=admin).status_code == 200
    for status, expected in (("discarded", ids[0]), ("pending", ids[1])):
        params = {"status": status, "limit": 1}
        assert api.get(path, headers=admin, params=params).json()[0]["draft_id"] == expected
        assert api.get(path, headers=login(api, "rd-test"), params=params).json() == []
    assert api.get(path, headers=admin, params={"status": "unknown"}).status_code == 422

def test_parent_options_project_only_required_fields(api):
    admin = login(api, "root-test")
    pid, _, _, batches, samples = lineage(api, admin)
    path = "/research/object-options"
    params = {"project_id": pid, "kinds": ["batch", "sample"]}
    rows = api.get(path, headers=admin, params=params).json()
    assert {row["id"] for row in rows} == set(batches + samples)
    assert all(set(row) == {"id", "kind", "name", "version"} for row in rows)
    assert api.get(path, headers=admin, params={**params, "limit": 1, "offset": 2}).json() == rows[2:3]
    assert api.get(path, headers=login(api, "rd-test"), params=params).status_code == 404
    assert api.get(path, headers=admin, params={"kinds": "task"}).status_code == 422

def test_upload_count_includes_only_visible_files_across_pages(api):
    admin = login(api, "root-test")
    researcher = login(api, "rd-test")
    ids = {upload_csv(api, admin)["upload_id"] for _ in range(2)}
    path = "/testing/data-uploads"
    pages = [api.get(path, headers=admin, params={"limit": 1, "offset": i}).json() for i in range(3)]
    assert [page["total"] for page in pages] == [2, 2, 2]
    assert {row["upload_id"] for page in pages for row in page["uploads"]} == ids
    assert api.get(path, headers=researcher).json()["total"] == 0
    assert api.get(path, headers=admin, params={"module_key": "other"}).json()["total"] == 0
