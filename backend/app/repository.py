from __future__ import annotations

from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from threading import RLock
from typing import Any
from uuid import uuid4

from dotenv import load_dotenv
from sqlalchemy import (
    JSON, Column, ForeignKey, Integer, LargeBinary, MetaData, String, Table,
    create_engine, inspect, select, text,
)
from sqlalchemy.dialects.mysql import LONGBLOB
from sqlalchemy.engine import Engine, URL
from sqlalchemy.pool import StaticPool

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)

SEED_PATH = Path(__file__).with_name("mock_data.json")
schema = MetaData()
accounts = Table(
    "rd_accounts", schema,
    Column("username", String(80), primary_key=True),
    Column("password_hash", String(255), nullable=False),
    Column("name", String(120), nullable=False),
    Column("role", String(20), nullable=False),
)
sessions = Table(
    "rd_sessions", schema,
    Column("digest", String(64), primary_key=True),
    Column("username", ForeignKey("rd_accounts.username"), nullable=False, index=True),
    Column("expires_at", Integer, nullable=False, index=True),
)
objects = Table(
    "rd_objects", schema,
    Column("id", String(80), primary_key=True),
    Column("kind", String(32), nullable=False, index=True),
    Column("project_id", ForeignKey("rd_objects.id"), index=True),
    Column("parent_id", ForeignKey("rd_objects.id"), index=True),
    Column("owner", String(80), nullable=False),
    Column("name", String(200), nullable=False),
    Column("version", Integer, nullable=False),
    Column("created_at", String(32), nullable=False),
    Column("updated_at", String(32), nullable=False),
    Column("data", JSON, nullable=False),
)
observations = Table(
    "rd_test_observations", schema,
    Column("test_id", ForeignKey("rd_objects.id"), primary_key=True),
    Column("line", Integer, primary_key=True),
    Column("data", JSON, nullable=False),
)
members = Table(
    "rd_project_members", schema,
    Column("project_id", ForeignKey("rd_objects.id"), primary_key=True),
    Column("username", ForeignKey("rd_accounts.username"), primary_key=True),
    Column("role", String(20), nullable=False),
)
events = Table(
    "rd_events", schema,
    Column("id", String(80), primary_key=True),
    Column("kind", String(32), nullable=False, index=True),
    Column("actor", String(80), nullable=False, index=True),
    Column("project_id", ForeignKey("rd_objects.id"), index=True),
    Column("object_id", String(80), index=True),
    Column("module_key", String(128), index=True),
    Column("created_at", String(32), nullable=False, index=True),
    Column("data", JSON, nullable=False),
)
uploads = Table(
    "rd_uploads", schema,
    Column("id", String(80), primary_key=True),
    Column("owner", String(80), nullable=False, index=True),
    Column("project_id", ForeignKey("rd_objects.id"), index=True),
    Column("import_id", ForeignKey("rd_objects.id")),
    Column("created_at", String(32), nullable=False),
    Column("data", JSON, nullable=False),
    Column("content", LargeBinary().with_variant(LONGBLOB(), "mysql")),
)
drafts = Table(
    "rd_drafts", schema,
    Column("id", String(80), primary_key=True),
    Column("owner", String(80), nullable=False, index=True),
    Column("project_id", ForeignKey("rd_objects.id"), index=True),
    Column("status", String(32), nullable=False),
    Column("data", JSON, nullable=False),
)
migrations = Table(
    "rd_migrations", schema,
    Column("version", Integer, primary_key=True),
    Column("applied_at", String(32), nullable=False),
)


class StorageConfigurationError(RuntimeError):
    pass


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex}"


def row_for(conn, table, key, *, lock=False):
    stmt = select(table).where(table.c.id == key)
    row = conn.execute(stmt.with_for_update() if lock else stmt).mappings().first()
    return dict(row) if row is not None else None


def audit(conn, kind, actor, data, *, project_id=None, object_id=None, module_key=None, event_id=None):
    entry = {
        "id": event_id or new_id("evt"), "kind": kind, "actor": actor,
        "project_id": project_id, "object_id": object_id, "module_key": module_key,
        "created_at": now(), "data": data,
    }
    conn.execute(events.insert().values(**entry))
    return entry


def _json(value):
    return json.loads(value) if isinstance(value, (str, bytes)) else value


def _legacy_time(value):
    if isinstance(value, datetime):
        return value.replace(tzinfo=timezone.utc).isoformat(timespec="milliseconds")
    return str(value) if value else now()


def migrate_legacy(conn) -> None:
    """Archive legacy data with unknown ownership for an administrator to review."""
    tables = set(inspect(conn).get_table_names())
    if "operation_records" in tables:
        for row in conn.execute(text("SELECT * FROM operation_records")).mappings():
            data = dict(_json(row["payload"]))
            context = data.pop("_research_context", None)
            record = {
                "record_id": row["record_id"], "module_key": row["module_key"],
                "operation_type": row["operation_type"], "values": data,
                "research_context": context, "ai_generated": bool(row["ai_generated"]),
                "actor": None, "created_at": _legacy_time(row["created_at"]),
            }
            audit(conn, "legacy_operation", "__legacy__", record,
                  module_key=row["module_key"], event_id=f"legacy_{row['record_id']}")
    if "data_uploads" in tables:
        for row in conn.execute(text("SELECT * FROM data_uploads")).mappings():
            data = _json(row["payload"])
            conn.execute(uploads.insert().values(
                id=row["upload_id"], owner="__legacy__", data=data,
                created_at=_legacy_time(row["created_at"]),
            ))
    if "agent_runs" in tables:
        for row in conn.execute(text("SELECT * FROM agent_runs")).mappings():
            audit(conn, "legacy_run", "__legacy__", {**dict(row),
                  "result_json": _json(row["result_json"]),
                  "created_at": _legacy_time(row["created_at"]),
                  "updated_at": _legacy_time(row["updated_at"])},
                  module_key=row["module_key"], event_id=f"legacy_{row['run_id']}")
    confirmed = {}
    if "page_data" in tables:
        for row in conn.execute(text("SELECT module_key, payload FROM page_data")).mappings():
            for item in (_json(row["payload"]) or {}).get("agent_confirmed", []):
                if isinstance(item, dict) and item.get("draft_id"):
                    confirmed[item["draft_id"]] = {**item, "module_key": row["module_key"]}
    if "agent_drafts" in tables:
        for row in conn.execute(text("SELECT * FROM agent_drafts")).mappings():
            draft_id = row["draft_id"]
            snapshot = confirmed.get(draft_id)
            status = "confirmed" if snapshot else row["status"]
            data = {
                "draft_id": draft_id, "run_id": row["run_id"], "module_key": row["module_key"],
                "type": row["draft_type"], "title": row["title"], "status": status,
                "payload": _json(row["payload"]), "legacy": True,
            }
            conn.execute(drafts.insert().values(
                id=draft_id, owner="__legacy__", status=status, data=data,
            ))
            if status == "confirmed":
                confirmed.setdefault(draft_id, data)
    for draft_id, item in confirmed.items():
        audit(conn, "legacy_confirmation", "__legacy__", item,
              module_key=item["module_key"], event_id=f"legacy_{draft_id}")


class MaterialRepository:
    def __init__(self, *, engine: Engine | None = None, demo: bool | None = None) -> None:
        self.demo = os.getenv("NEW_MATERIAL_USE_MEMORY") == "1" if demo is None else demo
        self._engine = engine
        self._ready = False
        self._lock = RLock()
        self._seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
        self._modules = {item["key"]: item for item in self._seed["modules"]}
        self.source = "explicit-demo-memory" if self.demo else "mysql"

    def _get_engine(self) -> Engine:
        if self._engine is None:
            if self.demo:
                self._engine = create_engine(
                    "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False},
                )
            else:
                name = os.getenv("NEW_MATERIAL_DB_NAME", "new_material")
                if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", name):
                    raise StorageConfigurationError("Invalid database name")
                try:
                    port = int(os.getenv("NEW_MATERIAL_DB_PORT", "3306"))
                    if not 1 <= port <= 65535:
                        raise ValueError()
                except ValueError as error:
                    raise StorageConfigurationError("Invalid database port") from error
                url = URL.create(
                    "mysql+pymysql",
                    username=os.getenv("NEW_MATERIAL_DB_USER", "root"),
                    password=os.getenv("NEW_MATERIAL_DB_PASSWORD", ""),
                    host=os.getenv("NEW_MATERIAL_DB_HOST", "127.0.0.1"),
                    port=port,
                    database=name, query={"charset": "utf8mb4"},
                )
                self._engine = create_engine(url, pool_pre_ping=True,
                                             connect_args={"connect_timeout": 3, "init_command": "SET time_zone = '+00:00'"})
        return self._engine

    def initialize(self) -> None:
        with self._lock:
            if self._ready:
                return
            engine = self._get_engine()
            with engine.connect() as conn:
                mysql = engine.dialect.name == "mysql"
                if mysql:
                    acquired = conn.execute(text(
                        "SELECT GET_LOCK(CONCAT('material-schema:', LEFT(DATABASE(), 47)), 15)"
                    )).scalar()
                    if acquired != 1:
                        raise StorageConfigurationError("Could not acquire database migration lock")
                    conn.commit()
                try:
                    with conn.begin():
                        schema.create_all(conn)
                        if conn.execute(select(migrations.c.version).where(
                            migrations.c.version == 1,
                        )).scalar_one_or_none() is None:
                            migrate_legacy(conn)
                            conn.execute(migrations.insert().values(version=1, applied_at=now()))
                        if self.demo:
                            from .auth import demo_accounts
                            conn.execute(accounts.insert(), demo_accounts())
                finally:
                    if mysql:
                        conn.execute(text("SELECT RELEASE_LOCK(CONCAT('material-schema:', LEFT(DATABASE(), 47)))"))
            self._ready = True

    @contextmanager
    def transaction(self):
        self.initialize()
        with self._lock if self.demo else nullcontext():
            with self._get_engine().begin() as conn:
                yield conn

    def ping(self):
        with self.transaction() as conn:
            conn.execute(text("SELECT 1"))

    def list_modules(self) -> list[dict[str, Any]]:
        if self.demo:
            return list(self._modules.values())
        return [{key: item[key] for key in ("key", "title", "category", "description", "tag", "icon")
                 if key in item} for item in self._modules.values()]

    def get_module(self, module_key: str) -> dict[str, Any] | None:
        return next((item for item in self.list_modules() if item["key"] == module_key), None)

    def bootstrap(self) -> dict[str, Any]:
        return {
            "modules": self.list_modules(), "groups": self._seed["groups"],
            "initial_key": self._seed["initial_key"], "source": self.source,
            "demo": self.demo,
        }

    def list_module_records(self, module_key: str) -> list[dict[str, Any]]:
        if not self.demo:
            return []
        page = self._seed["pages"].get(module_key, {})
        safe_key = re.sub(r"[^A-Za-z0-9_]+", "_", module_key).strip("_")
        return [
            {**record, "record_id": f"mock_{safe_key}_{index:02d}",
             "module_key": module_key, "source": "database-seed"}
            for index, record in enumerate(page.get("workbench", {}).get("records", []), start=1)
        ]

    def page_data(self, module_key: str) -> dict[str, Any] | None:
        module = self.get_module(module_key)
        if module is None:
            return None
        if not self.demo:
            return {"module": module, "workbench": {"records": []}, "database_records": [], "demo": False}
        page = dict(self._seed["pages"][module_key])
        records = self.list_module_records(module_key)
        page["workbench"] = {**page.get("workbench", {}), "records": records}
        page["database_records"] = records
        return page

    def screenshot_pages(self) -> list[dict[str, str]]:
        if not self.demo:
            return [{"key": key, "title": title} for key, title in (
                ("objects", "研发对象"), ("data-import", "数据导入"), ("workflow", "任务与评审"),
                ("assistant", "分析与草稿"), ("project-admin", "项目管理与导出"), ("history", "办理历史"),
            )]
        return [{"key": item["key"], "title": item["title"]} for item in self.list_modules()]


repository = MaterialRepository()
