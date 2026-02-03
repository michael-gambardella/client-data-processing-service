"""Client REST endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.client import (
    ClientCreate,
    ClientResponse,
    ClientStatusEnum,
    ClientStatusUpdate,
)
from app.security.auth import require_api_key, require_write_permission
from app.services.client_service import ClientService

router = APIRouter(prefix="/clients", tags=["clients"])


@router.post("", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
async def create_client(
    payload: ClientCreate,
    _: str = Depends(require_write_permission),
    db: AsyncSession = Depends(get_db),
) -> ClientResponse:
    """Create a new client record. Requires write API key."""
    svc = ClientService(db)
    try:
        client = await svc.create(payload, actor="api")
    except Exception as e:
        if "unique" in str(e).lower() or "duplicate" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Client with this external_id already exists",
            ) from e
        raise
    return ClientResponse.model_validate(client)


@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(
    client_id: UUID,
    _: str = Depends(require_api_key),
    db: AsyncSession = Depends(get_db),
) -> ClientResponse:
    """Get a client by id. Requires read or write API key."""
    svc = ClientService(db)
    client = await svc.get_by_id(client_id)
    if not client:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")
    return ClientResponse.model_validate(client)


@router.get("", response_model=list[ClientResponse])
async def list_clients(
    status: ClientStatusEnum | None = Query(None, description="Filter by status"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    _: str = Depends(require_api_key),
    db: AsyncSession = Depends(get_db),
) -> list[ClientResponse]:
    """List clients with optional status filter. Requires read or write API key."""
    svc = ClientService(db)
    clients = await svc.list_clients(status=status, limit=limit, offset=offset)
    return [ClientResponse.model_validate(c) for c in clients]


@router.put("/{client_id}/status", response_model=ClientResponse)
async def update_client_status(
    client_id: UUID,
    payload: ClientStatusUpdate,
    _: str = Depends(require_write_permission),
    db: AsyncSession = Depends(get_db),
) -> ClientResponse:
    """Update client status. Requires write API key."""
    svc = ClientService(db)
    client = await svc.update_status(client_id, payload.status, actor="api")
    if not client:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")
    return ClientResponse.model_validate(client)
