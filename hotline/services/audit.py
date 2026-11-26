"""Audit event writes. Callers commit."""

from __future__ import annotations

from sqlalchemy.orm import Session

from ..models import AuditEvent


def record(db: Session, actor_id: int, action: str, object_type: str, object_id: int) -> None:
    db.add(
        AuditEvent(
            actor_id=actor_id, action=action, object_type=object_type, object_id=object_id
        )
    )