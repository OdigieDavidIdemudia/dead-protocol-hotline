"""Saved sessions: demo auth, create/read/patch, ownership, run persistence and audit."""

from __future__ import annotations

import dataclasses

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from hotline.config import get_settings
from hotline.main import create_app
from hotline.models import AuditEvent, User

ROOT_TARGET = {"title": "Root menu", "host": "gopher", "port": 70, "selector": ""}


@pytest.fixture()
def app(tmp_path):
    settings = dataclasses.replace(get_settings(), db_path=tmp_path / "test.db")
    return create_app(settings)


@pytest.fixture()
def client(app):
    return TestClient(app)


@pytest.fixture()
def auth(client):
    token = client.post("/api/auth/demo").json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_reports_database_ok(client):
    assert client.get("/health").json()["database"] == "ok"


def test_items_require_the_demo_token(client):
    response = client.get("/api/items")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
    bad = client.get("/api/items", headers={"Authorization": "Bearer 1.forged"})
    assert bad.status_code == 401


def test_demo_auth_is_idempotent_and_sets_cookie(client):
    first = client.post("/api/auth/demo").json()
    second = client.post("/api/auth/demo").json()
    assert first == second
    assert "httponly" in client.post("/api/auth/demo").headers["set-cookie"].lower()
    assert client.get("/api/items").status_code == 200  # cookie alone is enough


def test_create_read_list_newest_first(client, auth):
    a = client.post("/api/items", json=ROOT_TARGET, headers=auth)
    assert a.status_code == 201
    assert a.json()["status"] == "draft"
    b = client.post("/api/items", json={**ROOT_TARGET, "title": "Second"}, headers=auth).json()
    listed = client.get("/api/items", headers=auth).json()["items"]
    assert [i["id"] for i in listed] == [b["id"], a.json()["id"]]
    assert client.get(f"/api/items/{b['id']}", headers=auth).json()["title"] == "Second"


def test_create_rejects_bad_selector_and_empty_title(client, auth):
    bad = client.post("/api/items", json={**ROOT_TARGET, "selector": "a\tb"}, headers=auth)
    assert bad.status_code == 422
    assert bad.json()["error"]["field"] == "selector"
    blank = client.post("/api/items", json={**ROOT_TARGET, "title": "  "}, headers=auth)
    assert blank.status_code == 422
    assert blank.json()["error"]["code"] == "validation_failed"
    extra = client.post("/api/items", json={**ROOT_TARGET, "status": "ok"}, headers=auth)
    assert extra.status_code == 422


def test_run_persists_the_same_transcript_as_replay(client, auth):
    item = client.post("/api/items", json=ROOT_TARGET, headers=auth).json()
    ran = client.post(f"/api/items/{item['id']}/run", headers=auth)
    assert ran.status_code == 200
    body = ran.json()
    assert body["status"] == "ok"
    replay = client.post(
        "/api/replay", json={"host": "gopher", "port": 70, "selector": ""}
    ).json()
    assert body["transcript"] == replay
    again = client.get(f"/api/items/{item['id']}", headers=auth).json()
    assert again["transcript"] == replay


def test_run_is_deterministic(client, auth):
    first = client.post("/api/items", json=ROOT_TARGET, headers=auth).json()["id"]
    second = client.post("/api/items", json=ROOT_TARGET, headers=auth).json()["id"]
    a = client.post(f"/api/items/{first}/run", headers=auth).json()["transcript"]
    b = client.post(f"/api/items/{second}/run", headers=auth).json()["transcript"]
    assert a == b


def test_run_on_unknown_target_is_200_with_error_status(client, auth):
    item = client.post(
        "/api/items", json={**ROOT_TARGET, "host": "nowhere.invalid"}, headers=auth
    ).json()
    ran = client.post(f"/api/items/{item['id']}/run", headers=auth)
    assert ran.status_code == 200
    assert ran.json()["status"] == "error"
    assert ran.json()["transcript"]["error"]["code"] == "no_fixture"


def test_run_on_recorded_failure_marks_error(client, auth):
    item = client.post(
        "/api/items", json={**ROOT_TARGET, "host": "cold.example"}, headers=auth
    ).json()
    ran = client.post(f"/api/items/{item['id']}/run", headers=auth)
    assert ran.status_code == 200
    assert ran.json()["status"] == "error"
    assert ran.json()["transcript"]["fixture"]["outcome"] != "ok"

def test_patch_allow_list_and_retarget_resets_transcript(client, auth):
    item = client.post("/api/items", json=ROOT_TARGET, headers=auth).json()
    client.post(f"/api/items/{item['id']}/run", headers=auth)
    renamed = client.patch(f"/api/items/{item['id']}", json={"title": "Renamed"}, headers=auth)
    assert renamed.json()["title"] == "Renamed"
    assert renamed.json()["status"] == "ok"  # rename keeps the transcript
    moved = client.patch(
        f"/api/items/{item['id']}", json={"selector": "/about"}, headers=auth
    ).json()
    assert moved["status"] == "draft"
    assert moved["transcript"] is None
    forbidden = client.patch(f"/api/items/{item['id']}", json={"status": "ok"}, headers=auth)
    assert forbidden.status_code == 422


def test_other_users_sessions_are_404(app, client, auth):
    item = client.post("/api/items", json=ROOT_TARGET, headers=auth).json()
    with app.state.session_factory() as db:
        other = User(email="intruder@hotline.local", display_name="Intruder")
        db.add(other)
        db.commit()
        from hotline.deps import sign

        token = sign(other.id, app.state.settings.token_secret)
    theirs = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/items", headers=theirs).json()["items"] == []
    for method, path in (
        ("get", f"/api/items/{item['id']}"),
        ("patch", f"/api/items/{item['id']}"),
        ("post", f"/api/items/{item['id']}/run"),
    ):
        kwargs = {"json": {"title": "x"}} if method == "patch" else {}
        response = getattr(client, method)(path, headers=theirs, **kwargs)
        assert response.status_code == 404, method
        assert response.json()["error"]["code"] == "not_found"


def test_actions_are_audited(app, client, auth):
    item = client.post("/api/items", json=ROOT_TARGET, headers=auth).json()
    client.patch(f"/api/items/{item['id']}", json={"title": "T"}, headers=auth)
    client.post(f"/api/items/{item['id']}/run", headers=auth)
    with app.state.session_factory() as db:
        actions = [e.action for e in db.scalars(select(AuditEvent).order_by(AuditEvent.id))]
    assert actions == ["session.create", "session.update", "session.run"]
