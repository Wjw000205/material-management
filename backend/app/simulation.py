from urllib.parse import quote, urlsplit
import os

from fastapi import HTTPException
import httpx

from .business import _change_object, conflict, object_for
from .repository import now


def configuration():
    url = os.getenv("NEW_MATERIAL_SIMULATION_URL", "").rstrip("/")
    token = os.getenv("NEW_MATERIAL_SIMULATION_TOKEN", "")
    if not url or not token:
        return None, "需配置 NEW_MATERIAL_SIMULATION_URL 和 NEW_MATERIAL_SIMULATION_TOKEN"
    try:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or any(
            [parsed.username, parsed.password, parsed.query, parsed.fragment]
        ):
            return None, "仿真地址需要有效 HTTPS 基地址"
    except ValueError:
        return None, "仿真地址格式错误"
    return "http", "configured"


def execute(conn, user, key, action):
    row = object_for(conn, user, key, kinds={"simulation"}, write=True, lock=True)
    mode, config = configuration()
    if not mode:
        raise HTTPException(503, config)
    data = dict(row["data"])
    if action == "submit" and data.get("engine_id"):
        return row
    if data["status"] == "completed":
        raise conflict("仿真已经完成")
    if action == "poll" and not data.get("engine_id"):
        raise conflict("仿真任务尚未提交")
    base = os.environ["NEW_MATERIAL_SIMULATION_URL"].rstrip("/")
    headers = {"Authorization": "Bearer " + os.environ["NEW_MATERIAL_SIMULATION_TOKEN"]}
    try:
        with httpx.Client(timeout=10, headers=headers) as client:
            if action == "submit":
                response = client.post(base + "/jobs", headers={"Idempotency-Key": key},
                                       json={"id": key, "parameters": data["parameters"]})
            else:
                response = client.get(base + "/jobs/" + quote(data["engine_id"], safe=""))
            response.raise_for_status()
            result = response.json()
        status = result["status"]
        engine_id = result.get("id", data.get("engine_id"))
        if not isinstance(engine_id, str) or not 1 <= len(engine_id) <= 200:
            raise ValueError("invalid id")
        if status not in {"queued", "running", "failed", "completed"}:
            raise ValueError("invalid status")
        log = str(result.get("log", ""))[:2000]
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError) as error:
        data["logs"] = [*data["logs"], {"time": now(), "actor": user["username"], "text": type(error).__name__}]
        data.update(last_attempt="failed")
        return _change_object(conn, user, row, data, "simulation_engine_error")

    data.update(engine_id=engine_id, engine_status=status, last_attempt="ok",
                status="awaiting_manual_result" if status == "completed" else status,
                logs=[*data["logs"], {"time": now(), "actor": user["username"], "text": log}])
    return _change_object(conn, user, row, data, "simulation_engine")
