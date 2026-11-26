"""Saved hotline sessions: create, read, update and run, with ownership checked here."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import Settings
from ..errors import NotFound, ValidationFailed
from ..models import HotlineSession, User
from ..protocol import BadSelector, validate_selector
from . import audit
from .fixtures import NoFixture, ReplayTransport
from .transcript import build_replay

EDITABLE = ("title", "host", "port", "selector")


def ensure_demo_user(db: Session, settings: Settings) -> User:
    user = db.scalar(select(User).where(User.email == settings.demo_email))
    if user is None:
        user = User(email=settings.demo_email, display_name=settings.demo_display_name)
        db.add(user)
        db.commit()
    return user


def _check_target(host: str, port: int, selector: str) -> None:
    if not host.strip():
        raise ValidationFailed("host must not be empty.", field="host")
    if not 1 <= port <= 65535:
        raise ValidationFailed("port must be between 1 and 65535.", field="port")
    try:
        validate_selector(selector)
    except BadSelector as exc:
        raise ValidationFailed(str(exc), field="selector") from exc


def create(db: Session, user: User, title: str, host: str, port: int, selector: str) -> HotlineSession:
    if not title.strip():
        raise ValidationFailed("title must not be empty.", field="title")
    _check_target(host, port, selector)
    item = HotlineSession(
        owner_id=user.id, title=title.strip(), host=host.strip(), port=port, selector=selector
    )
    db.add(item)
    db.flush()
    audit.record(db, user.id, "session.create", "session", item.id)
    db.commit()
    return item


def list_for(db: Session, user: User) -> list[HotlineSession]:
    stmt = (
        select(HotlineSession)
        .where(HotlineSession.owner_id == user.id)
        .order_by(HotlineSession.id.desc())
    )
    return list(db.scalars(stmt))


def get_owned(db: Session, user: User, item_id: int) -> HotlineSession:
    item = db.get(HotlineSession, item_id)
    if item is None or item.owner_id != user.id:
        raise NotFound("No such session.")
    return item


def update(db: Session, user: User, item_id: int, changes: dict[str, object]) -> HotlineSession:
    item = get_owned(db, user, item_id)
    unknown = set(changes) - set(EDITABLE)
    if unknown:
        raise ValidationFailed(f"cannot edit: {', '.join(sorted(unknown))}.")
    candidate = {name: changes.get(name, getattr(item, name)) for name in EDITABLE}
    if not str(candidate["title"]).strip():
        raise ValidationFailed("title must not be empty.", field="title")
    _check_target(str(candidate["host"]), int(candidate["port"]), str(candidate["selector"]))
    retargeted = any(candidate[k] != getattr(item, k) for k in ("host", "port", "selector"))
    for name, value in candidate.items():
        setattr(item, name, value)
    if retargeted:  # a stored transcript for the old target would be a lie
        item.status, item.payload = "draft", None
    audit.record(db, user.id, "session.update", "session", item.id)
    db.commit()
    return item


def run(
    db: Session, user: User, item_id: int, transport: ReplayTransport
) -> HotlineSession:
    """Replay the recorded fixture and store the transcript. A protocol failure is a result."""
    item = get_owned(db, user, item_id)
    try:
        fixture = transport.fetch(item.host, item.port, item.selector)
    except NoFixture as exc:
        item.status = "error"
        item.payload = {"error": exc.as_dict(), "targets": transport.targets()}
    else:
        replay = build_replay(fixture)
        item.status = "ok" if fixture.outcome == "ok" else "error"
        item.payload = replay
    audit.record(db, user.id, "session.run", "session", item.id)
    db.commit()
    return item