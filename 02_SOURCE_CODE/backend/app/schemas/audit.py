from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

EntityType = Literal["supplier", "supplier_bank_account", "payment_request", "user", "organization"]


class AuditEventResponse(BaseModel):
    id: UUID
    actor_name: str | None
    event_type: str
    entity_type: str
    entity_id: UUID
    # Readable name of the entity: supplier, invoice number, user...
    entity_label: str | None
    metadata: dict
    created_at: datetime


class AuditEventListResponse(BaseModel):
    items: list[AuditEventResponse]
    total: int
