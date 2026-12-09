from typing import Any
from uuid import UUID

import structlog

from ledger.common.pagination import PageList
from ledger.db.models import AuditLog
from ledger.domain.enums import AuditAction, AuditEntityType
from ledger.observability.request_context import get_request_id
from ledger.repositories.audit_log_repository import AuditLogRepository
from ledger.schemas.audit_log_query import AuditLogQuery

logger = structlog.get_logger(__name__)


class AuditLogService:
    def __init__(self, repository: AuditLogRepository) -> None:
        self._repository = repository

    async def record(
        self,
        action: AuditAction,
        entity_type: AuditEntityType,
        entity_id: UUID,
        changes: dict[str, Any] | None = None,
        actor: str | None = None,
    ) -> None:
        """Stages an audit row in the caller's transaction. It is not committed here."""
        await self._repository.add(
            AuditLog(
                request_id=get_request_id(),
                actor=actor,
                action=action.value,
                entity_type=entity_type.value,
                entity_id=entity_id,
                changes=changes,
            )
        )
        logger.info(
            "audit_recorded",
            action=action.value,
            entity_type=entity_type.value,
            entity_id=str(entity_id),
        )

    async def list(self, query: AuditLogQuery) -> PageList[AuditLog]:
        return await self._repository.list(query)

    @staticmethod
    def change(old: Any, new: Any) -> dict[str, Any]:
        return {"old": old, "new": new}
