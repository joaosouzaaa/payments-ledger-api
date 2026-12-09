from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ledger.db.session import get_session
from ledger.repositories.account_repository import AccountRepository
from ledger.repositories.audit_log_repository import AuditLogRepository
from ledger.services.account_service import AccountService
from ledger.services.audit_log_service import AuditLogService

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_audit_log_service(session: SessionDep) -> AuditLogService:
    return AuditLogService(AuditLogRepository(session))


AuditLogServiceDep = Annotated[AuditLogService, Depends(get_audit_log_service)]


def get_account_service(
    session: SessionDep, audit_log_service: AuditLogServiceDep
) -> AccountService:
    return AccountService(AccountRepository(session), audit_log_service)


AccountServiceDep = Annotated[AccountService, Depends(get_account_service)]
