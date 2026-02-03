"""Client API schemas and validation."""

import re
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

ClientStatusEnum = Literal["active", "inactive", "pending"]


EXTERNAL_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


class ClientCreate(BaseModel):
    """Payload for creating a client."""

    external_id: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    status: ClientStatusEnum = Field(default="pending")
    plan_type: str | None = Field(default=None, max_length=64)
    notes: str | None = Field(default=None, max_length=2000)

    @field_validator("external_id")
    @classmethod
    def external_id_alphanumeric(cls, v: str) -> str:
        if not EXTERNAL_ID_PATTERN.match(v):
            raise ValueError("external_id must be alphanumeric, hyphen, or underscore, 1-64 chars")
        return v


class ClientStatusUpdate(BaseModel):
    """Payload for updating only client status."""

    status: ClientStatusEnum


class ClientResponse(BaseModel):
    """Client record as returned by API."""

    id: UUID
    external_id: str
    name: str
    email: str
    status: str
    plan_type: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
