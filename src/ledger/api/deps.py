from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ledger.db.session import get_session
from ledger.repositories.account_repository import AccountRepository
from ledger.repositories.audit_log_repository import AuditLogRepository
from ledger.repositories.entry_repository import EntryRepository
from ledger.repositories.transaction_repository import TransactionRepository
from ledger.services.account_service import AccountService
from ledger.services.audit_log_service import AuditLogService
from ledger.services.transaction_service import TransactionService

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_audit_log_service(session: SessionDep) -> AuditLogService:
    return AuditLogService(AuditLogRepository(session))


AuditLogServiceDep = Annotated[AuditLogService, Depends(get_audit_log_service)]


def get_account_service(
    session: SessionDep, audit_log_service: AuditLogServiceDep
) -> AccountService:
    return AccountService(AccountRepository(session), EntryRepository(session), audit_log_service)


AccountServiceDep = Annotated[AccountService, Depends(get_account_service)]


def get_transaction_service(
    session: SessionDep, audit_log_service: AuditLogServiceDep
) -> TransactionService:
    return TransactionService(
        TransactionRepository(session),
        AccountRepository(session),
        EntryRepository(session),
        audit_log_service,
    )


TransactionServiceDep = Annotated[TransactionService, Depends(get_transaction_service)]
