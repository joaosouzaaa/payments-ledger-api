from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    occurred_at: datetime
    request_id: str | None
    actor: str | None
    action: str
    entity_type: str
    entity_id: UUID
    changes: dict[str, Any] | None
