"""Authed user journey through the running stack: JWT -> mutate -> DB -> delete.

Mints the same HS256 JWT the api issues after Discord OAuth, then drives a
playlist create/read/update/delete lifecycle through real gunicorn + Postgres,
asserting persistence in the DB at each step.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import asyncpg
import httpx
import jwt

API_URL = os.getenv("E2E_API_URL", "http://localhost:8000")
DB_DSN = os.getenv("E2E_DB_DSN", "postgresql://foundry:foundry@localhost:5432/foundry")
JWT_SECRET = os.getenv("E2E_JWT_SECRET", "e2e-test-secret-e2e-test-secret-01")

_USER_ID = "111222333444555666"


def _token() -> str:
    payload = {
        "sub": _USER_ID,
        "username": "JourneyUser",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


async def _stored_name(playlist_id: int) -> str | None:
    conn = await asyncpg.connect(DB_DSN)
    try:
        return await conn.fetchval(
            "SELECT name FROM playlists WHERE id = $1", playlist_id
        )
    finally:
        await conn.close()


async def test_authed_playlist_journey() -> None:
    auth = {"Authorization": f"Bearer {_token()}"}
    name = f"Journey {uuid4().hex[:8]}"
    async with httpx.AsyncClient(base_url=API_URL, timeout=15) as client:
        created = await client.post(
            "/music/playlists", json={"name": name, "is_public": True}, headers=auth
        )
        assert created.status_code == 201, created.text
        assert created.json()["owner_discord_id"] == _USER_ID
        playlist_id = created.json()["id"]

        # Persisted, and in the public list a visitor reads.
        assert await _stored_name(playlist_id) == name
        listed = await client.get("/music/playlists")
        assert any(p["id"] == playlist_id for p in listed.json())

        updated = await client.patch(
            f"/music/playlists/{playlist_id}",
            json={"name": f"{name} 2"},
            headers=auth,
        )
        assert updated.status_code == 200
        assert await _stored_name(playlist_id) == f"{name} 2"

        deleted = await client.delete(f"/music/playlists/{playlist_id}", headers=auth)
        assert deleted.status_code == 204

    assert await _stored_name(playlist_id) is None


async def test_invalid_token_rejected() -> None:
    async with httpx.AsyncClient(base_url=API_URL, timeout=15) as client:
        resp = await client.post(
            "/music/playlists",
            json={"name": "x"},
            headers={"Authorization": "Bearer not.a.valid.jwt"},
        )
    assert resp.status_code == 401
