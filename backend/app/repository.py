from __future__ import annotations

from datetime import datetime
import json
import os
import re
import uuid
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL
from sqlalchemy.exc import SQLAlchemyError

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)

SEED_PATH = Path(__file__).with_name("mock_data.json")
DB_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_]+$")


class MaterialRepository:
    def __init__(self) -> None:
        self._engine: Engine | None = None
        self._ready = False
        self._memory_seed: dict[str, Any] | None = None
        self._memory_agent_runs: dict[str, dict[str, Any]] = {}
        self._memory_agent_drafts: dict[str, dict[str, Any]] = {}
        self._memory_operation_records: dict[str, list[dict[str, Any]]] = {}
        self._memory_data_uploads: dict[str, dict[str, Any]] = {}
        self.source = "mysql"

    def _db_settings(self) -> dict[str, Any]:
        return {
            "host": os.getenv("NEW_MATERIAL_DB_HOST", "127.0.0.1"),
            "port": int(os.getenv("NEW_MATERIAL_DB_PORT", "3306")),
            "name": os.getenv("NEW_MATERIAL_DB_NAME", "new_material"),
            "user": os.getenv("NEW_MATERIAL_DB_USER")
            or os.getenv("SHOP_AGENT_DB_USERNAME")
            or "root",
            "password": os.getenv("NEW_MATERIAL_DB_PASSWORD")
            or os.getenv("SHOP_AGENT_DB_PASSWORD")
            or "",
        }

    def _url(self, database: str | None) -> URL:
        settings = self._db_settings()
        return URL.create(
            "mysql+pymysql",
            username=settings["user"],
            password=settings["password"],
            host=settings["host"],
            port=settings["port"],
            database=database,
            query={"charset": "utf8mb4"},
        )

    def _load_seed(self) -> dict[str, Any]:
        return json.loads(SEED_PATH.read_text(encoding="utf-8"))

    def _ensure_database(self) -> None:
        name = self._db_settings()["name"]
        if not DB_NAME_PATTERN.match(name):
            raise RuntimeError("Invalid MySQL database name")

        server_engine = create_engine(self._url(None), future=True, pool_pre_ping=True)
        try:
            with server_engine.begin() as conn:
                conn.execute(
                    text(
                        f"CREATE DATABASE IF NOT EXISTS `{name}` "
                        "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                    )
                )
        finally:
            server_engine.dispose()

    def _get_engine(self) -> Engine:
        if self._engine is None:
            self._ensure_database()
            self._engine = create_engine(
                self._url(self._db_settings()["name"]),
                future=True,
                pool_pre_ping=True,
            )
        return self._engine

    def _create_schema(self, engine: Engine) -> None:
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS modules (
                      id INT AUTO_INCREMENT PRIMARY KEY,
                      module_key VARCHAR(128) NOT NULL UNIQUE,
                      sort_index INT NOT NULL,
                      payload JSON NOT NULL,
                      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        ON UPDATE CURRENT_TIMESTAMP
                    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                    """
                )
            )
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS page_data (
                      module_key VARCHAR(128) NOT NULL PRIMARY KEY,
                      payload JSON NOT NULL,
                      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        ON UPDATE CURRENT_TIMESTAMP
                    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                    """
                )
            )
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS module_mock_records (
                      record_id VARCHAR(80) NOT NULL PRIMARY KEY,
                      module_key VARCHAR(128) NOT NULL,
                      sort_index INT NOT NULL,
                      name VARCHAR(255) NOT NULL,
                      material VARCHAR(255) NOT NULL,
                      stage VARCHAR(128) NOT NULL,
                      result VARCHAR(255) NOT NULL,
                      payload JSON NOT NULL,
                      source VARCHAR(64) NOT NULL,
                      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        ON UPDATE CURRENT_TIMESTAMP,
                      INDEX idx_module_mock_records_module_key (module_key),
                      INDEX idx_module_mock_records_sort_index (sort_index)
                    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                    """
                )
            )
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS system_meta (
                      meta_key VARCHAR(128) NOT NULL PRIMARY KEY,
                      meta_value LONGTEXT NOT NULL,
                      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        ON UPDATE CURRENT_TIMESTAMP
                    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                    """
                )
            )
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS agent_runs (
                      run_id VARCHAR(64) NOT NULL PRIMARY KEY,
                      module_key VARCHAR(128) NOT NULL,
                      instruction TEXT NOT NULL,
                      intent VARCHAR(64) NOT NULL,
                      status VARCHAR(32) NOT NULL,
                      result_json JSON NOT NULL,
                      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        ON UPDATE CURRENT_TIMESTAMP
                    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                    """
                )
            )
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS agent_drafts (
                      draft_id VARCHAR(64) NOT NULL PRIMARY KEY,
                      run_id VARCHAR(64) NOT NULL,
                      module_key VARCHAR(128) NOT NULL,
                      draft_type VARCHAR(64) NOT NULL,
                      title VARCHAR(255) NOT NULL,
                      status VARCHAR(32) NOT NULL,
                      payload JSON NOT NULL,
                      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        ON UPDATE CURRENT_TIMESTAMP,
                      INDEX idx_agent_drafts_run_id (run_id)
                    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                    """
                )
            )
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS operation_records (
                      record_id VARCHAR(64) NOT NULL PRIMARY KEY,
                      module_key VARCHAR(128) NOT NULL,
                      operation_type VARCHAR(80) NOT NULL,
                      payload JSON NOT NULL,
                      ai_generated BOOLEAN NOT NULL DEFAULT FALSE,
                      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                      INDEX idx_operation_records_module_key (module_key),
                      INDEX idx_operation_records_created_at (created_at)
                    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                    """
                )
            )
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS data_uploads (
                      upload_id VARCHAR(64) NOT NULL PRIMARY KEY,
                      module_key VARCHAR(128) NOT NULL,
                      original_name VARCHAR(255) NOT NULL,
                      stored_name VARCHAR(255) NOT NULL,
                      payload JSON NOT NULL,
                      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                      INDEX idx_data_uploads_module_key (module_key),
                      INDEX idx_data_uploads_created_at (created_at)
                    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                    """
                )
            )

    def _read_meta(self, engine: Engine, key: str) -> str | None:
        with engine.connect() as conn:
            row = conn.execute(
                text("SELECT meta_value FROM system_meta WHERE meta_key = :key"),
                {"key": key},
            ).mappings().first()
        return None if row is None else str(row["meta_value"])

    @staticmethod
    def _record_id(module_key: str, index: int) -> str:
        safe_key = re.sub(r"[^A-Za-z0-9_]+", "_", module_key).strip("_")
        return f"mock_{safe_key}_{index + 1:02d}"

    @classmethod
    def _module_record_from_seed(
        cls,
        module_key: str,
        index: int,
        record: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            "record_id": cls._record_id(module_key, index),
            "module_key": module_key,
            "name": str(record.get("name") or f"{module_key}记录{index + 1}"),
            "material": str(record.get("material") or "先进新材料研发体系"),
            "stage": str(record.get("stage") or "数据复核"),
            "result": str(record.get("result") or "待处理"),
            "source": "database-seed",
            **record,
        }

    @staticmethod
    def _seed_record_count(seed: dict[str, Any]) -> int:
        return sum(
            len(page.get("workbench", {}).get("records", []))
            for page in seed["pages"].values()
        )

    def _seed_if_needed(self, engine: Engine) -> None:
        seed = self._load_seed()
        current_version = self._read_meta(engine, "seed_version")
        with engine.connect() as conn:
            module_count = conn.execute(text("SELECT COUNT(*) FROM modules")).scalar_one()
            record_count = conn.execute(text("SELECT COUNT(*) FROM module_mock_records")).scalar_one()
        if (
            current_version == seed["version"]
            and int(module_count) >= len(seed["modules"])
            and int(record_count) >= self._seed_record_count(seed)
        ):
            return

        with engine.begin() as conn:
            conn.execute(text("DELETE FROM module_mock_records"))
            conn.execute(text("DELETE FROM page_data"))
            conn.execute(text("DELETE FROM modules"))
            for index, module in enumerate(seed["modules"], start=1):
                conn.execute(
                    text(
                        """
                        INSERT INTO modules (module_key, sort_index, payload)
                        VALUES (:module_key, :sort_index, :payload)
                        """
                    ),
                    {
                        "module_key": module["key"],
                        "sort_index": index,
                        "payload": json.dumps(module, ensure_ascii=False),
                    },
                )
            for module_key, payload in seed["pages"].items():
                conn.execute(
                    text(
                        """
                        INSERT INTO page_data (module_key, payload)
                        VALUES (:module_key, :payload)
                        """
                    ),
                    {
                        "module_key": module_key,
                        "payload": json.dumps(payload, ensure_ascii=False),
                    },
                )
            for module_key, payload in seed["pages"].items():
                for index, record in enumerate(payload.get("workbench", {}).get("records", [])):
                    next_record = self._module_record_from_seed(module_key, index, record)
                    conn.execute(
                        text(
                            """
                            INSERT INTO module_mock_records
                              (record_id, module_key, sort_index, name, material, stage, result, payload, source)
                            VALUES
                              (:record_id, :module_key, :sort_index, :name, :material, :stage, :result, :payload, :source)
                            """
                        ),
                        {
                            "record_id": next_record["record_id"],
                            "module_key": module_key,
                            "sort_index": index + 1,
                            "name": next_record["name"],
                            "material": next_record["material"],
                            "stage": next_record["stage"],
                            "result": next_record["result"],
                            "payload": json.dumps(next_record, ensure_ascii=False),
                            "source": next_record["source"],
                        },
                    )
            meta = {
                "seed_version": seed["version"],
                "initial_key": seed["initial_key"],
                "groups": json.dumps(seed["groups"], ensure_ascii=False),
            }
            for key, value in meta.items():
                conn.execute(
                    text(
                        """
                        INSERT INTO system_meta (meta_key, meta_value)
                        VALUES (:meta_key, :meta_value)
                        ON DUPLICATE KEY UPDATE meta_value = VALUES(meta_value)
                        """
                    ),
                    {"meta_key": key, "meta_value": value},
                )

    def _ensure_ready(self) -> None:
        if self._ready or self._memory_seed is not None:
            return
        if os.getenv("NEW_MATERIAL_USE_MEMORY") == "1":
            self._memory_seed = self._load_seed()
            self.source = "seed-json"
            return
        try:
            engine = self._get_engine()
            self._create_schema(engine)
            self._seed_if_needed(engine)
            self._ready = True
            self.source = "mysql"
        except SQLAlchemyError as exc:
            self._memory_seed = self._load_seed()
            self.source = f"seed-json-fallback:{type(exc).__name__}"

    @staticmethod
    def _decode_payload(value: Any) -> Any:
        if isinstance(value, str):
            return json.loads(value)
        return value

    def list_modules(self) -> list[dict[str, Any]]:
        self._ensure_ready()
        if self._memory_seed is not None:
            return self._memory_seed["modules"]
        assert self._engine is not None
        with self._engine.connect() as conn:
            rows = conn.execute(
                text("SELECT payload FROM modules ORDER BY sort_index ASC")
            ).mappings().all()
        return [self._decode_payload(row["payload"]) for row in rows]

    def get_module(self, module_key: str) -> dict[str, Any] | None:
        return next((item for item in self.list_modules() if item["key"] == module_key), None)

    def bootstrap(self) -> dict[str, Any]:
        self._ensure_ready()
        modules = self.list_modules()
        if self._memory_seed is not None:
            return {
                "modules": modules,
                "groups": self._memory_seed["groups"],
                "initial_key": self._memory_seed["initial_key"],
                "source": self.source,
            }
        assert self._engine is not None
        groups = json.loads(self._read_meta(self._engine, "groups") or "[]")
        initial_key = self._read_meta(self._engine, "initial_key") or modules[0]["key"]
        return {
            "modules": modules,
            "groups": groups,
            "initial_key": initial_key,
            "source": self.source,
        }

    def page_data(self, module_key: str) -> dict[str, Any] | None:
        self._ensure_ready()
        if self._memory_seed is not None:
            page = self._memory_seed["pages"].get(module_key)
            if page is None:
                return None
            next_page = dict(page)
            self._attach_module_records(next_page, module_key)
            next_page["operation_records"] = self.list_operation_records(module_key)
            return next_page
        assert self._engine is not None
        with self._engine.connect() as conn:
            row = conn.execute(
                text("SELECT payload FROM page_data WHERE module_key = :module_key"),
                {"module_key": module_key},
            ).mappings().first()
        if row is None:
            return None
        page = self._decode_payload(row["payload"])
        self._attach_module_records(page, module_key)
        page["operation_records"] = self.list_operation_records(module_key)
        return page

    def _attach_module_records(self, page: dict[str, Any], module_key: str) -> None:
        records = self.list_module_records(module_key)
        if not records:
            return
        workbench = dict(page.get("workbench") or {})
        workbench["records"] = records
        page["workbench"] = workbench
        page["database_records"] = records

    def list_module_records(self, module_key: str) -> list[dict[str, Any]]:
        self._ensure_ready()
        if self._memory_seed is not None:
            page = self._memory_seed["pages"].get(module_key)
            if page is None:
                return []
            return [
                self._module_record_from_seed(module_key, index, record)
                for index, record in enumerate(page.get("workbench", {}).get("records", []))
            ]
        assert self._engine is not None
        with self._engine.connect() as conn:
            rows = conn.execute(
                text(
                    """
                    SELECT payload
                    FROM module_mock_records
                    WHERE module_key = :module_key
                    ORDER BY sort_index ASC
                    """
                ),
                {"module_key": module_key},
            ).mappings().all()
        return [self._decode_payload(row["payload"]) for row in rows]

    @staticmethod
    def _created_at_value(value: Any) -> str:
        if isinstance(value, datetime):
            return value.isoformat(sep=" ", timespec="seconds")
        return str(value)

    def list_operation_records(self, module_key: str, limit: int = 8) -> list[dict[str, Any]]:
        self._ensure_ready()
        if self._memory_seed is not None:
            return list(self._memory_operation_records.get(module_key, []))[:limit]
        assert self._engine is not None
        with self._engine.connect() as conn:
            rows = conn.execute(
                text(
                    """
                    SELECT record_id, module_key, operation_type, payload, ai_generated, created_at
                    FROM operation_records
                    WHERE module_key = :module_key
                    ORDER BY created_at DESC
                    LIMIT :limit
                    """
                ),
                {"module_key": module_key, "limit": limit},
            ).mappings().all()
        records: list[dict[str, Any]] = []
        for row in rows:
            values = dict(self._decode_payload(row["payload"]) or {})
            research_context = values.pop("_research_context", None)
            records.append(
                {
                    "record_id": row["record_id"],
                    "module_key": row["module_key"],
                    "operation_type": row["operation_type"],
                    "values": values,
                    "research_context": research_context,
                    "ai_generated": bool(row["ai_generated"]),
                    "created_at": self._created_at_value(row["created_at"]),
                }
            )
        return records

    def create_operation_record(
        self,
        module_key: str,
        operation_type: str,
        values: dict[str, Any],
        ai_generated: bool,
        research_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        self._ensure_ready()
        record = {
            "record_id": f"opr_{uuid.uuid4().hex[:16]}",
            "module_key": module_key,
            "operation_type": operation_type,
            "values": values,
            "research_context": research_context,
            "ai_generated": ai_generated,
            "created_at": datetime.now().isoformat(sep=" ", timespec="seconds"),
        }
        if self._memory_seed is not None:
            records = self._memory_operation_records.setdefault(module_key, [])
            records.insert(0, record)
            del records[20:]
            return record
        assert self._engine is not None
        stored_values = dict(values)
        if research_context:
            stored_values["_research_context"] = research_context
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO operation_records
                      (record_id, module_key, operation_type, payload, ai_generated)
                    VALUES
                      (:record_id, :module_key, :operation_type, :payload, :ai_generated)
                    """
                ),
                {
                    "record_id": record["record_id"],
                    "module_key": module_key,
                    "operation_type": operation_type,
                    "payload": json.dumps(stored_values, ensure_ascii=False),
                    "ai_generated": ai_generated,
                },
            )
        return record

    def create_data_upload(self, upload: dict[str, Any]) -> dict[str, Any]:
        self._ensure_ready()
        record = dict(upload)
        if self._memory_seed is not None:
            self._memory_data_uploads[record["upload_id"]] = record
            return record
        assert self._engine is not None
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO data_uploads
                      (upload_id, module_key, original_name, stored_name, payload)
                    VALUES
                      (:upload_id, :module_key, :original_name, :stored_name, :payload)
                    """
                ),
                {
                    "upload_id": record["upload_id"],
                    "module_key": record["module_key"],
                    "original_name": record["original_name"],
                    "stored_name": record["stored_name"],
                    "payload": json.dumps(record, ensure_ascii=False),
                },
            )
        return record

    def list_data_uploads(self, module_key: str = "data-import", limit: int = 20) -> list[dict[str, Any]]:
        self._ensure_ready()
        if self._memory_seed is not None:
            records = [
                item for item in self._memory_data_uploads.values()
                if item.get("module_key") == module_key
            ]
            return sorted(records, key=lambda item: item.get("created_at", ""), reverse=True)[:limit]
        assert self._engine is not None
        with self._engine.connect() as conn:
            rows = conn.execute(
                text(
                    """
                    SELECT payload, created_at
                    FROM data_uploads
                    WHERE module_key = :module_key
                    ORDER BY created_at DESC
                    LIMIT :limit
                    """
                ),
                {"module_key": module_key, "limit": limit},
            ).mappings().all()
        records: list[dict[str, Any]] = []
        for row in rows:
            record = dict(self._decode_payload(row["payload"]) or {})
            record["created_at"] = self._created_at_value(row["created_at"])
            records.append(record)
        return records

    def get_data_upload(self, upload_id: str) -> dict[str, Any] | None:
        self._ensure_ready()
        if self._memory_seed is not None:
            return self._memory_data_uploads.get(upload_id)
        assert self._engine is not None
        with self._engine.connect() as conn:
            row = conn.execute(
                text("SELECT payload, created_at FROM data_uploads WHERE upload_id = :upload_id"),
                {"upload_id": upload_id},
            ).mappings().first()
        if row is None:
            return None
        record = dict(self._decode_payload(row["payload"]) or {})
        record["created_at"] = self._created_at_value(row["created_at"])
        return record

    def delete_data_upload(self, upload_id: str) -> dict[str, Any] | None:
        self._ensure_ready()
        record = self.get_data_upload(upload_id)
        if record is None:
            return None
        if self._memory_seed is not None:
            self._memory_data_uploads.pop(upload_id, None)
            return record
        assert self._engine is not None
        with self._engine.begin() as conn:
            conn.execute(
                text("DELETE FROM data_uploads WHERE upload_id = :upload_id"),
                {"upload_id": upload_id},
            )
        return record

    def create_agent_run(
        self,
        module_key: str,
        instruction: str,
        intent: str,
        result: dict[str, Any],
    ) -> dict[str, Any]:
        self._ensure_ready()
        run_id = f"run_{uuid.uuid4().hex[:16]}"
        run = {
            "run_id": run_id,
            "module_key": module_key,
            "instruction": instruction,
            "intent": intent,
            "status": "completed",
            "result": result,
        }
        if self._memory_seed is not None:
            self._memory_agent_runs[run_id] = run
            return run
        assert self._engine is not None
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO agent_runs
                      (run_id, module_key, instruction, intent, status, result_json)
                    VALUES
                      (:run_id, :module_key, :instruction, :intent, :status, :result_json)
                    """
                ),
                {
                    "run_id": run_id,
                    "module_key": module_key,
                    "instruction": instruction,
                    "intent": intent,
                    "status": "completed",
                    "result_json": json.dumps(result, ensure_ascii=False),
                },
            )
        return run

    def create_agent_draft(
        self,
        run_id: str,
        module_key: str,
        draft_type: str,
        title: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        self._ensure_ready()
        draft_id = f"draft_{uuid.uuid4().hex[:16]}"
        draft = {
            "draft_id": draft_id,
            "run_id": run_id,
            "module_key": module_key,
            "type": draft_type,
            "title": title,
            "status": "pending",
            "payload": payload,
        }
        if self._memory_seed is not None:
            self._memory_agent_drafts[draft_id] = draft
            return draft
        assert self._engine is not None
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO agent_drafts
                      (draft_id, run_id, module_key, draft_type, title, status, payload)
                    VALUES
                      (:draft_id, :run_id, :module_key, :draft_type, :title, :status, :payload)
                    """
                ),
                {
                    "draft_id": draft_id,
                    "run_id": run_id,
                    "module_key": module_key,
                    "draft_type": draft_type,
                    "title": title,
                    "status": "pending",
                    "payload": json.dumps(payload, ensure_ascii=False),
                },
            )
        return draft

    def get_agent_draft(self, draft_id: str) -> dict[str, Any] | None:
        self._ensure_ready()
        if self._memory_seed is not None:
            return self._memory_agent_drafts.get(draft_id)
        assert self._engine is not None
        with self._engine.connect() as conn:
            row = conn.execute(
                text(
                    """
                    SELECT draft_id, run_id, module_key, draft_type, title, status, payload
                    FROM agent_drafts
                    WHERE draft_id = :draft_id
                    """
                ),
                {"draft_id": draft_id},
            ).mappings().first()
        if row is None:
            return None
        return {
            "draft_id": row["draft_id"],
            "run_id": row["run_id"],
            "module_key": row["module_key"],
            "type": row["draft_type"],
            "title": row["title"],
            "status": row["status"],
            "payload": self._decode_payload(row["payload"]),
        }

    def update_agent_draft_status(self, draft_id: str, status: str) -> dict[str, Any] | None:
        self._ensure_ready()
        if self._memory_seed is not None:
            draft = self._memory_agent_drafts.get(draft_id)
            if draft is None:
                return None
            draft["status"] = status
            return draft
        assert self._engine is not None
        with self._engine.begin() as conn:
            result = conn.execute(
                text(
                    """
                    UPDATE agent_drafts
                    SET status = :status
                    WHERE draft_id = :draft_id
                    """
                ),
                {"draft_id": draft_id, "status": status},
            )
        if result.rowcount == 0:
            return None
        return self.get_agent_draft(draft_id)

    def append_confirmed_agent_result(self, module_key: str, draft: dict[str, Any]) -> dict[str, Any] | None:
        self._ensure_ready()
        page = self.page_data(module_key)
        if page is None:
            return None
        next_page = dict(page)
        confirmed = list(next_page.get("agent_confirmed", []))
        confirmed.append(
            {
                "draft_id": draft["draft_id"],
                "run_id": draft["run_id"],
                "type": draft["type"],
                "title": draft["title"],
                "status": "confirmed",
                "payload": draft["payload"],
            }
        )
        next_page["agent_confirmed"] = confirmed[-12:]
        if self._memory_seed is not None:
            self._memory_seed["pages"][module_key] = next_page
            return next_page
        assert self._engine is not None
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    """
                    UPDATE page_data
                    SET payload = :payload
                    WHERE module_key = :module_key
                    """
                ),
                {
                    "module_key": module_key,
                    "payload": json.dumps(next_page, ensure_ascii=False),
                },
            )
        return next_page

    def screenshot_pages(self) -> list[dict[str, str]]:
        return [{"key": item["key"], "title": item["title"]} for item in self.list_modules()]


repository = MaterialRepository()
