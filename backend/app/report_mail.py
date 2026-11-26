"""SMTP is an optional delivery adapter for generated, access-controlled reports."""
from email.message import EmailMessage
from email.utils import parseaddr
import json
import os
import smtplib
import ssl
from urllib.parse import urlsplit


def mail_settings():
    if os.getenv("NEW_MATERIAL_REPORT_EMAIL") != "1":
        return None, "disabled"
    try:
        users = json.loads(os.getenv("NEW_MATERIAL_SMTP_RECIPIENTS", "{}"))
        smtp_port = int(os.getenv("NEW_MATERIAL_SMTP_PORT", "465"))
        sender = os.environ["NEW_MATERIAL_SMTP_FROM"]
        host = os.environ["NEW_MATERIAL_SMTP_HOST"]
        base = os.environ["NEW_MATERIAL_REPORT_PUBLIC_URL"].rstrip("/")
        parsed = urlsplit(base)
        def valid_address(value):
            return isinstance(value, str) and parseaddr(value)[1] == value and "@" in value and not (
                "\r" in value or "\n" in value
            )
        if not isinstance(users, dict) or not users or not all(map(valid_address, users.values())):
            return None, "invalid_recipients"
        if (not valid_address(sender) or not 1 <= smtp_port <= 65535 or not host
                or parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
                or parsed.query or parsed.fragment):
            return None, "invalid_configuration"
        username = os.getenv("NEW_MATERIAL_SMTP_USER")
        password = os.getenv("NEW_MATERIAL_SMTP_PASSWORD")
        if bool(username) != bool(password):
            return None, "invalid_credentials_configuration"
    except (KeyError, ValueError, TypeError):
        return None, "invalid_configuration"
    return {
        "host": host, "port": smtp_port, "sender": sender, "username": username, "password": password,
        "recipients": users, "base": base,
    }, "configured"


def send_report_notice(settings, artifact_id, recipients):
    envelope = [settings["recipients"][user] for user in recipients]
    message = EmailMessage()
    message["From"] = settings["sender"]
    message["To"] = "undisclosed-recipients:;"
    message["Subject"] = "新材料研发项目报表已生成"
    message["Message-ID"] = f"<{artifact_id}@{settings['sender'].partition('@')[2]}>"
    message.set_content(f"请使用项目账户登录，前往任务与评审的报表与导出入口下载。\n"
                        f"{settings['base']}/?page=workflow\n报表编号：{artifact_id}")
    # Failures during send_message may follow server acceptance. The caller records an uncertain state.
    client = smtplib.SMTP_SSL(settings["host"], settings["port"], timeout=15,
                             context=ssl.create_default_context())
    try:
        if settings["username"]:
            client.login(settings["username"], settings["password"])
        try:
            refused = client.send_message(message, to_addrs=envelope)
        except (smtplib.SMTPException, OSError):
            return "uncertain"
        return "partial" if refused else "sent"
    finally:
        client.close()
