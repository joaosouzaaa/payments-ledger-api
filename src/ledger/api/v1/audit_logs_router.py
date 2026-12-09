from typing import Annotated

from fastapi import APIRouter, Query

from ledger.api.deps import AuditLogServiceDep
from ledger.common.pagination import PageList
from ledger.schemas.audit_log_query import AuditLogQuery
from ledger.schemas.audit_log_schemas import AuditLogRead

router = APIRouter(prefix="/audit-logs", tags=["audit-logs"])


@router.get("", response_model=PageList[AuditLogRead])
async def list_audit_logs(
    service: AuditLogServiceDep, query: Annotated[AuditLogQuery, Query()]
) -> PageList[AuditLogRead]:
    """Read-only, newest first. Optionally filter by entity type and entity id."""
    page = await service.list(query)
    return page.map(AuditLogRead.model_validate)
