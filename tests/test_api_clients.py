"""API endpoint tests: clients CRUD and auth."""

import pytest
from httpx import AsyncClient

from tests.conftest import READ_KEY, WRITE_KEY


@pytest.mark.asyncio
async def test_health(client: AsyncClient) -> None:
    """Health endpoint does not require auth."""
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_create_client_requires_write_key(client: AsyncClient) -> None:
    """POST /clients without key returns 401."""
    r = await client.post(
        "/clients",
        json={
            "external_id": "ext-1",
            "name": "Jane Doe",
            "email": "jane@example.com",
        },
    )
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_create_client_read_key_forbidden(client: AsyncClient) -> None:
    """POST /clients with read-only key returns 403."""
    r = await client.post(
        "/clients",
        json={
            "external_id": "ext-1",
            "name": "Jane Doe",
            "email": "jane@example.com",
        },
        headers={"X-API-Key": READ_KEY},
    )
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_create_client_success(client: AsyncClient) -> None:
    """POST /clients with write key creates client and returns 201."""
    r = await client.post(
        "/clients",
        json={
            "external_id": "ext-101",
            "name": "Jane Doe",
            "email": "jane@example.com",
            "status": "pending",
        },
        headers={"X-API-Key": WRITE_KEY},
    )
    assert r.status_code == 201
    data = r.json()
    assert data["external_id"] == "ext-101"
    assert data["name"] == "Jane Doe"
    assert data["email"] == "jane@example.com"
    assert data["status"] == "pending"
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_get_client_requires_auth(client: AsyncClient) -> None:
    """GET /clients/{id} without key returns 401."""
    r = await client.get("/clients/00000000-0000-0000-0000-000000000001")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_get_client_not_found(client: AsyncClient) -> None:
    """GET /clients/{id} with valid key returns 404 for unknown id."""
    r = await client.get(
        "/clients/00000000-0000-0000-0000-000000000001",
        headers={"X-API-Key": READ_KEY},
    )
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_client_success(client: AsyncClient) -> None:
    """Create then get client by id."""
    create_r = await client.post(
        "/clients",
        json={
            "external_id": "ext-get-1",
            "name": "Get Test",
            "email": "get@example.com",
        },
        headers={"X-API-Key": WRITE_KEY},
    )
    assert create_r.status_code == 201
    cid = create_r.json()["id"]

    r = await client.get(f"/clients/{cid}", headers={"X-API-Key": READ_KEY})
    assert r.status_code == 200
    assert r.json()["external_id"] == "ext-get-1"


@pytest.mark.asyncio
async def test_list_clients_empty(client: AsyncClient) -> None:
    """GET /clients returns empty list when no clients."""
    r = await client.get("/clients", headers={"X-API-Key": READ_KEY})
    assert r.status_code == 200
    assert r.json() == []


@pytest.mark.asyncio
async def test_list_clients_filter_status(client: AsyncClient) -> None:
    """GET /clients?status=active returns only active clients."""
    await client.post(
        "/clients",
        json={
            "external_id": "ext-a1",
            "name": "Active One",
            "email": "a1@example.com",
            "status": "active",
        },
        headers={"X-API-Key": WRITE_KEY},
    )
    await client.post(
        "/clients",
        json={
            "external_id": "ext-p1",
            "name": "Pending One",
            "email": "p1@example.com",
            "status": "pending",
        },
        headers={"X-API-Key": WRITE_KEY},
    )

    r = await client.get("/clients?status=active", headers={"X-API-Key": READ_KEY})
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 1
    assert data[0]["status"] == "active"


@pytest.mark.asyncio
async def test_update_status_success(client: AsyncClient) -> None:
    """PUT /clients/{id}/status updates status."""
    create_r = await client.post(
        "/clients",
        json={
            "external_id": "ext-status-1",
            "name": "Status Test",
            "email": "status@example.com",
            "status": "pending",
        },
        headers={"X-API-Key": WRITE_KEY},
    )
    assert create_r.status_code == 201
    cid = create_r.json()["id"]

    r = await client.put(
        f"/clients/{cid}/status",
        json={"status": "active"},
        headers={"X-API-Key": WRITE_KEY},
    )
    assert r.status_code == 200
    assert r.json()["status"] == "active"


@pytest.mark.asyncio
async def test_validation_external_id_rejected(client: AsyncClient) -> None:
    """Invalid external_id returns 422."""
    r = await client.post(
        "/clients",
        json={
            "external_id": "invalid space and !",
            "name": "X",
            "email": "x@example.com",
        },
        headers={"X-API-Key": WRITE_KEY},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_validation_email_rejected(client: AsyncClient) -> None:
    """Invalid email returns 422."""
    r = await client.post(
        "/clients",
        json={
            "external_id": "ext-email",
            "name": "X",
            "email": "not-an-email",
        },
        headers={"X-API-Key": WRITE_KEY},
    )
    assert r.status_code == 422
