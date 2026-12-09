from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ledger.common.pagination import PageList, paginate
from ledger.db.models import AuditLog
from ledger.schemas.audit_log_query import AuditLogQuery


class AuditLogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, audit_log: AuditLog) -> AuditLog:
        self._session.add(audit_log)
        await self._session.flush()
        await self._session.refresh(audit_log)
        return audit_log

    async def list(self, query: AuditLogQuery) -> PageList[AuditLog]:
        statement = select(AuditLog).order_by(AuditLog.occurred_at.desc(), AuditLog.id)
        if query.entity_type is not None:
            statement = statement.where(AuditLog.entity_type == query.entity_type.value)
        if query.entity_id is not None:
            statement = statement.where(AuditLog.entity_id == query.entity_id)
        return await paginate(self._session, statement, query)
