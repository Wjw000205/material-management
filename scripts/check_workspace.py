"""Run the built workspace against an isolated, non-demo FastAPI instance."""
import importlib
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep

import uvicorn
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app import auth
from app.assistant_records import save_run
from app.business import create_object
from app.business_models import Project, Task
from app.repository import MaterialRepository, accounts
from app.testing_data import store_file
from app.upload_service import prepare_material_upload


def seed(repo):
    user = {"username": "workspace-test", "name": "测试员", "role": "admin"}
    with repo.transaction() as conn:
        conn.execute(accounts.insert().values(**user, password_hash=auth.hash_password("workspace-test-password")))
        projects = [create_object(conn, user, Project(kind="project", name=f"项目{i:02}", family="陶瓷"))
                    for i in range(51)]
        for i in range(30):
            create_object(conn, user, Task(kind="task", name=f"任务{i}", parent_id=projects[0]["id"],
                                           assignee=user["username"]))
        for i in range(31):
            content = f"x,y\n1,{i}\n2,2".encode()
            meta = prepare_material_upload(f"data{i}.csv", "text/csv", content, {})
            store_file(conn, user, meta, content)
        save_run(conn, user, "overview", "测试", {"drafts": [
            {"title": "验证草稿", "type": "analysis", "payload": {}}
        ]})


def run(engine):
    main = importlib.import_module("app.main")
    main.repository = auth.repository = MaterialRepository(engine=engine, demo=False)
    seed(main.repository)
    main.app.mount("/", StaticFiles(directory=ROOT / "frontend/dist", html=True))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(main.app, log_level="warning"))
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = monotonic() + 10
            while not server.started:
                if not thread.is_alive() or monotonic() > deadline:
                    raise RuntimeError("测试服务启动失败")
                sleep(0.05)
            subprocess.run(["node", str(ROOT / "frontend/scripts/check-workspace.mjs"),
                            f"http://127.0.0.1:{sock.getsockname()[1]}"], check=True)
        finally:
            server.should_exit = True
            thread.join(timeout=10)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        engine = create_engine(f"sqlite:///{Path(folder).as_posix()}/workspace.sqlite")
        try:
            run(engine)
        finally:
            engine.dispose()
