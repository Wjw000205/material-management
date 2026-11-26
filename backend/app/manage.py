from __future__ import annotations

from argparse import ArgumentParser
from getpass import getpass
import hashlib
import json
import re
import time

from fastapi import HTTPException
from sqlalchemy import delete, select, update

from .auth import hash_password
from .repository import accounts, audit, repository, row_for, sessions, uploads
from .testing_data import original_bytes


def main():
    parser = ArgumentParser(description="新材料研发项目智能管理系统软件 V1.0 数据库维护")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("migrate")
    commands.add_parser("purge-expired-sessions")
    commands.add_parser("recover-legacy-files")
    scheduler = commands.add_parser("run-report-scheduler")
    scheduler.add_argument("--send-email", action="store_true")
    account = commands.add_parser("account")
    account.add_argument("username")
    account.add_argument("--name", required=True)
    account.add_argument("--role", choices=("admin", "researcher", "viewer"), required=True)
    args = parser.parse_args()
    if repository.demo:
        parser.error("维护命令需要使用正式数据库")
    if args.action == "migrate":
        repository.ping()
        print("Database schema and legacy migration are ready.")
        return
    if args.action == "purge-expired-sessions":
        with repository.transaction() as conn:
            result = conn.execute(delete(sessions).where(sessions.c.expires_at <= int(time.time())))
        print(f"Removed {result.rowcount} expired sessions.")
        return
    if args.action == "run-report-scheduler":
        from .report_scheduler import run_due
        outcomes = run_due(repository, send_email=args.send_email)
        print(json.dumps(outcomes))
        email = outcomes.get("email", {})
        return int(bool(outcomes["failed"] or email.get("failed") or email.get("uncertain") or
                        (args.send_email and email.get("configuration") != "configured")))
    if args.action == "recover-legacy-files":
        with repository.transaction() as conn:
            keys = list(conn.execute(select(uploads.c.id).where(
                uploads.c.owner == "__legacy__", uploads.c.content.is_(None),
            )).scalars())
        failures = 0
        for upload_id in keys:
            with repository.transaction() as conn:
                row = row_for(conn, uploads, upload_id, lock=True)
                if row["content"] is not None:
                    continue
                try:
                    content = original_bytes(row)
                except (OSError, ValueError, HTTPException) as error:
                    print(f"{upload_id}: {type(error).__name__}")
                    failures += 1
                    continue
                if hashlib.sha256(content).hexdigest() != row["data"].get("sha256"):
                    print(f"{upload_id}: digest mismatch")
                    failures += 1
                    continue
                conn.execute(update(uploads).where(uploads.c.id == upload_id).values(content=content))
        print(f"{len(keys)} legacy files checked, {failures} failed.")
        return 1 if failures else 0

    if not re.fullmatch(r"[A-Za-z0-9_.-]{2,80}", args.username) or not 1 <= len(args.name.strip()) <= 120:
        parser.error("invalid username or display name")
    password = getpass("Password: ")
    if not 12 <= len(password) <= 128 or password != getpass("Repeat password: "):
        parser.error("password must match and contain 12 to 128 characters")
    values = {"password_hash": hash_password(password), "name": args.name.strip(), "role": args.role}
    with repository.transaction() as conn:
        exists = conn.execute(select(accounts.c.username).where(
            accounts.c.username == args.username,
        ).with_for_update()).scalar_one_or_none()
        if exists:
            conn.execute(update(accounts).where(accounts.c.username == exists).values(**values))
            conn.execute(delete(sessions).where(sessions.c.username == exists))
        else:
            conn.execute(accounts.insert().values(username=args.username, **values))
        audit(conn, "account_configuration", "__maintenance__", {"username": args.username, "role": args.role})
    print(f"Account {args.username} saved.")


if __name__ == "__main__":
    raise SystemExit(main())
