"""Saved hotline sessions. Ownership and validation live in `services/hotlines.py`."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from ..deps import current_user, get_db
from ..models import User
from ..schemas import ItemCreate, ItemPatch, item_out
from ..services import hotlines

router = APIRouter(prefix="/api/items", tags=["items"])


@router.get("")
def list_items(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return {"items": [item_out(i) for i in hotlines.list_for(db, user)]}


@router.post("", status_code=201)
def create_item(
    body: ItemCreate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    item = hotlines.create(db, user, body.title, body.host, body.port, body.selector)
    return item_out(item, detail=True)


@router.get("/{item_id}")
def read_item(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return item_out(hotlines.get_owned(db, user, item_id), detail=True)


@router.patch("/{item_id}")
def patch_item(
    item_id: int,
    body: ItemPatch,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    return item_out(hotlines.update(db, user, item_id, changes), detail=True)


@router.post("/{item_id}/run")
def run_item(
    item_id: int,
    request: Request,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    """Replay, persist and audit. 200 even when the recording is a protocol error."""
    item = hotlines.run(db, user, item_id, request.app.state.transport)
    return item_out(item, detail=True)