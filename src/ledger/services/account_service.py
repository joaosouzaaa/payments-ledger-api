from uuid import UUID

from ledger.common.pagination import PageList, PageParameters
from ledger.db.models import Account
from ledger.domain.enums import AccountStatus, AuditAction, AuditEntityType
from ledger.domain.errors import AccountNotFoundError
from ledger.repositories.account_repository import AccountRepository
from ledger.services.audit_log_service import AuditLogService


class AccountService:
    def __init__(self, repository: AccountRepository, audit_log_service: AuditLogService) -> None:
        self._repository = repository
        self._audit = audit_log_service

    async def create(self, name: str) -> Account:
        account = await self._repository.add(Account(name=name))
        change = self._audit.change
        await self._audit.record(
            AuditAction.ACCOUNT_CREATED,
            AuditEntityType.ACCOUNT,
            account.id,
            {"name": change(None, account.name), "status": change(None, account.status.value)},
        )
        await self._repository.commit()
        return account

    async def get(self, account_id: UUID) -> Account:
        account = await self._repository.get(account_id)
        if account is None:
            raise AccountNotFoundError(account_id)
        return account

    async def list(self, page_parameters: PageParameters) -> PageList[Account]:
        return await self._repository.list(page_parameters)

    async def close(self, account_id: UUID) -> Account:
        # TODO(transactions): refuse to close an account with a non-zero balance.
        account = await self.get(account_id)
        if account.status is AccountStatus.CLOSED:
            return account  # Idempotent: no state change, so nothing to audit.

        account.status = AccountStatus.CLOSED
        await self._audit.record(
            AuditAction.ACCOUNT_CLOSED,
            AuditEntityType.ACCOUNT,
            account.id,
            {"status": self._audit.change(AccountStatus.ACTIVE.value, AccountStatus.CLOSED.value)},
        )
        await self._repository.commit()
        return account
