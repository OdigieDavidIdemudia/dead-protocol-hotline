"""One seeded demo user. The token is an HMAC-signed id, not a credential store."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from ..deps import COOKIE, get_db, sign
from ..services import hotlines

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/demo")
def demo_login(request: Request, response: Response, db: Session = Depends(get_db)):
    """Idempotent. Returns a bearer token for the CLI and sets an HttpOnly cookie for the web UI."""
    settings = request.app.state.settings
    user = hotlines.ensure_demo_user(db, settings)
    token = sign(user.id, settings.token_secret)
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax")
    return {
        "token": token,
        "user": {"id": user.id, "email": user.email, "display_name": user.display_name},
    }