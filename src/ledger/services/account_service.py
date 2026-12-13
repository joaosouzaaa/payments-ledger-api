from decimal import Decimal
from uuid import UUID

from ledger.common.pagination import PageList, PageParameters
from ledger.db.models import Account, Entry
from ledger.domain.enums import AccountStatus, AccountType, AuditAction, AuditEntityType
from ledger.domain.errors import (
    AccountHasBalanceError,
    AccountNotFoundError,
    ExternalAccountError,
)
from ledger.repositories.account_repository import AccountRepository
from ledger.repositories.entry_repository import EntryRepository
from ledger.services.audit_log_service import AuditLogService


class AccountService:
    def __init__(
        self,
        repository: AccountRepository,
        entries: EntryRepository,
        audit_log_service: AuditLogService,
    ) -> None:
        self._repository = repository
        self._entries = entries
        self._audit = audit_log_service

    async def create(self, name: str, overdraft_limit: Decimal) -> Account:
        account = await self._repository.add(Account(name=name, overdraft_limit=overdraft_limit))
        change = self._audit.change
        await self._audit.record(
            AuditAction.ACCOUNT_CREATED,
            AuditEntityType.ACCOUNT,
            account.id,
            {
                "name": change(None, account.name),
                "status": change(None, account.status.value),
                "type": change(None, account.type.value),
                "overdraft_limit": change(None, f"{overdraft_limit:.2f}"),
            },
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

    async def get_balance(self, account_id: UUID) -> Decimal:
        await self.get(account_id)
        balances = await self._entries.balances([account_id])
        return balances.get(account_id, Decimal(0))

    async def list_entries(
        self, account_id: UUID, page_parameters: PageParameters
    ) -> PageList[Entry]:
        await self.get(account_id)
        return await self._entries.list_by_account(account_id, page_parameters)

    async def close(self, account_id: UUID) -> Account:
        locked = await self._repository.get_for_update([account_id])
        if not locked:
            raise AccountNotFoundError(account_id)
        account = locked[0]
        if account.type is AccountType.EXTERNAL:
            raise ExternalAccountError(account_id)
        if account.status is AccountStatus.CLOSED:
            return account

        balances = await self._entries.balances([account_id])
        if balances.get(account_id, 0) != 0:
            raise AccountHasBalanceError(account_id)

        account.status = AccountStatus.CLOSED
        await self._audit.record(
            AuditAction.ACCOUNT_CLOSED,
            AuditEntityType.ACCOUNT,
            account.id,
            {"status": self._audit.change(AccountStatus.ACTIVE.value, AccountStatus.CLOSED.value)},
        )
        await self._repository.commit()
        return account
