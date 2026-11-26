"""Request dependencies: a database session and the current demo user."""

from __future__ import annotations

import base64
import hashlib
import hmac
from collections.abc import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from .errors import Unauthorized
from .models import User

COOKIE = "hotline_token"


def sign(user_id: int, secret: str) -> str:
    mac = hmac.new(secret.encode(), str(user_id).encode(), hashlib.sha256).digest()
    return f"{user_id}.{base64.urlsafe_b64encode(mac).decode().rstrip('=')}"


def verify(token: str, secret: str) -> int | None:
    head, _, _ = token.partition(".")
    if not head.isdigit():
        return None
    if not hmac.compare_digest(token, sign(int(head), secret)):
        return None
    return int(head)


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as session:
        yield session


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    header = request.headers.get("authorization", "")
    token = header[7:].strip() if header.lower().startswith("bearer ") else ""
    token = token or request.cookies.get(COOKIE, "")
    user_id = verify(token, request.app.state.settings.token_secret) if token else None
    user = db.get(User, user_id) if user_id is not None else None
    if user is None:
        raise Unauthorized("Dial the demo line first: POST /api/auth/demo.")
    return user