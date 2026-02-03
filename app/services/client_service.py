"""Client CRUD and audit logging."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditLog
from app.models.client import Client, ClientStatus
from app.schemas.client import ClientCreate, ClientStatusEnum


class ClientService:
    """Create, read, update client records and write audit log."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(self, payload: ClientCreate, actor: str = "system") -> Client:
        """Create client and append audit log entry."""
        status_enum = ClientStatus(payload.status)
        client = Client(
            external_id=payload.external_id,
            name=payload.name,
            email=payload.email,
            status=status_enum,
            plan_type=payload.plan_type,
            notes=payload.notes,
        )
        self._db.add(client)
        await self._db.flush()

        audit = AuditLog(
            client_id=client.id,
            action="create",
            actor=actor,
            new_values=payload.model_dump(),
        )
        self._db.add(audit)
        await self._db.flush()
        return client

    async def get_by_id(self, client_id: UUID, include_deleted: bool = False) -> Client | None:
        """Return client by id; by default exclude soft-deleted."""
        q = select(Client).where(Client.id == client_id)
        if not include_deleted:
            q = q.where(Client.deleted_at.is_(None))
        result = await self._db.execute(q)
        return result.scalar_one_or_none()

    async def list_clients(
        self,
        status: ClientStatusEnum | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Client]:
        """List clients with optional status filter; excludes soft-deleted."""
        q = select(Client).where(Client.deleted_at.is_(None))
        if status is not None:
            q = q.where(Client.status == ClientStatus(status))
        q = q.order_by(Client.created_at.desc()).limit(limit).offset(offset)
        result = await self._db.execute(q)
        return list(result.scalars().all())

    async def update_status(
        self,
        client_id: UUID,
        new_status: ClientStatusEnum,
        actor: str = "system",
    ) -> Client | None:
        """Update client status and append audit log."""
        client = await self.get_by_id(client_id)
        if not client:
            return None
        old_status = client.status.value
        new_enum = ClientStatus(new_status)
        client.status = new_enum
        await self._db.flush()

        audit = AuditLog(
            client_id=client.id,
            action="status_change",
            actor=actor,
            old_values={"status": old_status},
            new_values={"status": new_status},
        )
        self._db.add(audit)
        await self._db.flush()
        await self._db.refresh(client)  # load updated_at from DB before returning
        return client

    async def get_audit_log(self, client_id: UUID) -> list[AuditLog]:
        """Return audit entries for a client (e.g. for compliance)."""
        q = (
            select(AuditLog)
            .where(AuditLog.client_id == client_id)
            .order_by(AuditLog.created_at.desc())
        )
        result = await self._db.execute(q)
        return list(result.scalars().all())
