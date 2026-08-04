from __future__ import annotations

from copy import deepcopy
from typing import Any


USERS: dict[str, dict[str, Any]] = {
    "admin": {
        "password": "admin123",
        "user": {
            "username": "admin",
            "name": "\u6750\u6599\u7814\u53d1\u7ba1\u7406\u5458",
            "role": "\u6750\u6599\u7814\u53d1\u7ba1\u7406\u5458",
            "department": "\u65b0\u6750\u6599\u7814\u53d1\u4e2d\u5fc3",
            "permissions": ["project", "material", "lab", "ai", "governance"],
        },
    },
    "researcher": {
        "password": "material123",
        "user": {
            "username": "researcher",
            "name": "\u7814\u53d1\u5de5\u7a0b\u5e08",
            "role": "\u65b0\u6750\u6599\u7814\u53d1\u5de5\u7a0b\u5e08",
            "department": "\u65b0\u6750\u6599\u7814\u53d1\u4e2d\u5fc3",
            "permissions": ["project", "material", "lab", "ai"],
        },
    },
}

SESSION_TTL_SECONDS = 24 * 60 * 60
TOKEN_PREFIX = "nm-session"


def authenticate_user(username: str, password: str) -> dict[str, Any] | None:
    account = USERS.get(username.strip())
    if account is None or account["password"] != password:
        return None
    return build_session(username.strip())


def session_from_authorization(authorization: str | None) -> dict[str, Any] | None:
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    return session_from_token(token)


def session_from_token(token: str) -> dict[str, Any] | None:
    parts = token.split("-", 2)
    if len(parts) != 3 or "-".join(parts[:2]) != TOKEN_PREFIX:
        return None
    username = parts[2]
    if username not in USERS:
        return None
    expected = token_for_username(username)
    if token != expected:
        return None
    return build_session(username)


def build_session(username: str) -> dict[str, Any]:
    user = deepcopy(USERS[username]["user"])
    return {
        "token": token_for_username(username),
        "user": user,
        "expires_in": SESSION_TTL_SECONDS,
    }


def token_for_username(username: str) -> str:
    return f"{TOKEN_PREFIX}-{username}"
