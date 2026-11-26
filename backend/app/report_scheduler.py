from datetime import datetime, timedelta, timezone
import smtplib

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from .business import _change_object, object_for
from .repository import accounts, audit, objects, row_for
from .workflow_models import ReportRequest
from .workflow_services import build_report
from .report_mail import mail_settings, send_report_notice


def run_due(repo, *, send_email=False):
    """Generate project report deliveries for current recipients; retry failed runs."""
    stamp = datetime.now(timezone.utc)
    with repo.transaction() as conn:
        ids = list(conn.execute(select(objects.c.id).where(objects.c.kind == "report_subscription")).scalars())
    outcomes = {"generated": 0, "failed": 0, "skipped": 0}
    for key in ids:
        with repo.transaction() as conn:
            row = row_for(conn, objects, key, lock=True)
            data = dict(row["data"])
            if data["status"] != "active" or datetime.fromisoformat(data["next_run_at"]) > stamp:
                outcomes["skipped"] += 1
                continue
            owner = conn.execute(select(accounts).where(accounts.c.username == row["owner"])).mappings().one()
            user = dict(owner)
            try:
                with conn.begin_nested():
                    for name in data["recipients"]:
                        recipient = conn.execute(select(accounts).where(accounts.c.username == name)).mappings().one()
                        object_for(conn, dict(recipient), row["project_id"], kinds={"project"})
                    artifact = build_report(conn, user, ReportRequest(project_id=row["project_id"]),
                                            recipients=data["recipients"])
            except (HTTPException, SQLAlchemyError, ValueError) as error:
                failures = data.get("failures", 0) + 1
                data.update(failures=failures, last_run="failed", last_error=type(error).__name__,
                            next_run_at=(stamp + timedelta(minutes=2 ** min(failures, 10))).isoformat())
                outcomes["failed"] += 1
            else:
                data.update(failures=0, last_run="generated", last_error=None,
                            last_artifact_id=artifact["id"],
                            email={"status": "pending", "artifact_id": artifact["id"], "attempts": 0},
                            next_run_at=(stamp + timedelta(days=data["interval_days"])).isoformat())
                outcomes["generated"] += 1
            _change_object(conn, user, row, data, "subscription_run")
    if send_email:
        outcomes["email"] = deliver_pending(repo, ids, stamp)
    return outcomes


def deliver_pending(repo, ids, stamp):
    settings, state = mail_settings()
    if not settings:
        return {"configuration": state, "sent": 0}
    result = {"configuration": state, "sent": 0, "failed": 0, "uncertain": 0}
    for key in ids:
        with repo.transaction() as conn:
            row = row_for(conn, objects, key, lock=True)
            email = row["data"].get("email", {})
            recipients = list(dict.fromkeys(row["data"]["recipients"]))
            if email.get("status") not in {"pending", "retry"} or (
                email.get("retry_at") and datetime.fromisoformat(email["retry_at"]) > stamp
            ):
                continue
            sender = conn.execute(select(accounts).where(accounts.c.username == row["owner"])).mappings().one()
            actor = dict(sender)
            try:
                for name in recipients:
                    if name not in settings["recipients"]:
                        raise HTTPException(422, "recipient configuration")
                    recipient = conn.execute(select(accounts).where(accounts.c.username == name)).mappings().one()
                    object_for(conn, dict(recipient), row["project_id"], kinds={"project"})
            except HTTPException:
                _change_object(conn, actor, row, {**row["data"], "email": {
                    **email, "status": "retry", "error": "recipient_not_available",
                    "retry_at": (stamp + timedelta(minutes=15)).isoformat(),
                }}, "report_email")
                result["failed"] += 1
                continue
            email = {**email, "status": "sending", "attempts": email["attempts"] + 1, "claimed_at": stamp.isoformat()}
            _change_object(conn, actor, row, {**row["data"], "email": email}, "report_email")
        try:
            state = send_report_notice(settings, email["artifact_id"], recipients)
        except (smtplib.SMTPException, OSError):
            status = {**email, "status": "retry", "error": "smtp_preflight_failure",
                      "retry_at": (stamp + timedelta(minutes=2 ** min(email["attempts"], 10))).isoformat()}
            result["failed"] += 1
        else:
            status = {**email, "status": state, "completed_at": datetime.now(timezone.utc).isoformat()}
            result["sent" if state == "sent" else "uncertain"] += 1
        with repo.transaction() as conn:
            row = row_for(conn, objects, key, lock=True)
            if row["data"]["email"]["artifact_id"] == email["artifact_id"]:
                _change_object(conn, actor, row, {**row["data"], "email": status}, "report_email")
    return result
