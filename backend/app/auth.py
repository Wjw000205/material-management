from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time

from fastapi import Header, HTTPException
from sqlalchemy import delete, select

from .repository import StorageConfigurationError, accounts, repository, sessions

SESSION_TTL_SECONDS = 24 * 60 * 60
PASSWORD_ROUNDS = 600_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PASSWORD_ROUNDS)
    return f"pbkdf2-sha256${PASSWORD_ROUNDS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    _, rounds, salt, digest = encoded.split("$")
    actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(rounds))
    return hmac.compare_digest(actual, bytes.fromhex(digest))


def demo_accounts():
    return [
        {"username": "admin", "password_hash": hash_password("admin123"),
         "name": "材料研发管理员", "role": "admin"},
        {"username": "researcher", "password_hash": hash_password("material123"),
         "name": "研发工程师", "role": "researcher"},
    ]


def public_account(account):
    role = account["role"]
    permissions = ["project", "material", "lab", "ai"] if role != "viewer" else []
    return {
        "username": account["username"], "name": account["name"], "role": role,
        "department": "新材料研发中心",
        "permissions": [*permissions, "governance"] if role == "admin" else permissions,
    }


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def authenticate_user(username: str, password: str):
    with repository.transaction() as conn:
        account = conn.execute(select(accounts).where(
            accounts.c.username == username.strip(),
        )).mappings().first()
        if account is None or not verify_password(password, account["password_hash"]):
            return None
        try:
            ttl = int(os.getenv("NEW_MATERIAL_SESSION_TTL", str(SESSION_TTL_SECONDS)))
            if not 1 <= ttl <= SESSION_TTL_SECONDS:
                raise ValueError()
        except ValueError as error:
            raise StorageConfigurationError("Invalid session TTL") from error
        token = secrets.token_urlsafe(32)
        timestamp = int(time.time())
        conn.execute(sessions.insert().values(
            digest=_digest(token), username=account["username"], expires_at=timestamp + ttl,
        ))
        return {"token": token, "user": public_account(account), "expires_in": ttl}


def require_session(authorization: str | None = Header(default=None)):
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() == "bearer" and len(token) == 43:
        with repository.transaction() as conn:
            row = conn.execute(select(accounts, sessions.c.expires_at).join(sessions).where(
                sessions.c.digest == _digest(token), sessions.c.expires_at > int(time.time()),
            )).mappings().first()
        if row:
            return {"user": public_account(row), "digest": _digest(token),
                    "expires_in": row["expires_at"] - int(time.time())}
    raise HTTPException(status_code=401, detail="会话无效或已过期", headers={"WWW-Authenticate": "Bearer"})


def revoke_session(session):
    with repository.transaction() as conn:
        conn.execute(delete(sessions).where(sessions.c.digest == session["digest"]))


def session_user(session):
    return session["user"]
