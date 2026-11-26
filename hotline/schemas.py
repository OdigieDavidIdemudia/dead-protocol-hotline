"""Request and response models for the item API."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from .models import HotlineSession


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=120)
    host: str = Field(min_length=1, max_length=253)
    port: int = Field(default=70, ge=1, le=65535)
    selector: str = Field(default="", max_length=255)


class ItemPatch(BaseModel):
    """Allow-list of editable fields. Anything else is rejected, not ignored."""

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=120)
    host: str | None = Field(default=None, min_length=1, max_length=253)
    port: int | None = Field(default=None, ge=1, le=65535)
    selector: str | None = Field(default=None, max_length=255)


def item_out(item: HotlineSession, *, detail: bool = False) -> dict[str, object]:
    body: dict[str, object] = {
        "id": item.id,
        "title": item.title,
        "status": item.status,
        "target": {"host": item.host, "port": item.port, "selector": item.selector},
        "created_at": item.created_at.isoformat(),
        "updated_at": item.updated_at.isoformat(),
    }
    if detail:
        body["transcript"] = item.payload
    return body