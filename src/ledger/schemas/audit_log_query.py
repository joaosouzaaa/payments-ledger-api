from uuid import UUID

from ledger.common.pagination import PageParameters
from ledger.domain.enums import AuditEntityType


class AuditLogQuery(PageParameters):
    entity_type: AuditEntityType | None = None
    entity_id: UUID | None = None
