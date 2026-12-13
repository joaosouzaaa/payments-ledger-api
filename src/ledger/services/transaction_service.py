from collections import defaultdict
from collections.abc import Sequence
from decimal import Decimal
from uuid import UUID

from ledger.db.models import Entry, Transaction
from ledger.domain.enums import AccountStatus, AuditAction, AuditEntityType, EntryDirection
from ledger.domain.errors import (
    AccountClosedError,
    AccountNotFoundError,
    InsufficientFundsError,
    TransactionNotFoundError,
    UnbalancedTransactionError,
)
from ledger.repositories.account_repository import AccountRepository
from ledger.repositories.entry_repository import EntryRepository
from ledger.repositories.transaction_repository import TransactionRepository
from ledger.schemas.transaction_schemas import EntryCreate
from ledger.services.audit_log_service import AuditLogService


class TransactionService:
    def __init__(
        self,
        transactions: TransactionRepository,
        accounts: AccountRepository,
        entries: EntryRepository,
        audit_log_service: AuditLogService,
    ) -> None:
        self._transactions = transactions
        self._accounts = accounts
        self._entries = entries
        self._audit = audit_log_service

    async def post(self, description: str, entries: Sequence[EntryCreate]) -> Transaction:
        self._ensure_balanced(entries)

        account_ids = sorted({entry.account_id for entry in entries})
        accounts = {a.id: a for a in await self._accounts.get_for_update(account_ids)}

        net_effect: dict[UUID, Decimal] = defaultdict(Decimal)
        for entry in entries:
            sign = 1 if entry.direction is EntryDirection.CREDIT else -1
            net_effect[entry.account_id] += sign * entry.amount

        balances = await self._entries.balances(account_ids)
        for account_id in account_ids:
            account = accounts.get(account_id)
            if account is None:
                raise AccountNotFoundError(account_id)
            if account.status is AccountStatus.CLOSED:
                raise AccountClosedError(account_id)
            projected = balances.get(account_id, Decimal(0)) + net_effect[account_id]
            limit = account.overdraft_limit
            if limit is not None and projected < -limit:
                raise InsufficientFundsError(account_id)

        transaction = await self._transactions.add(
            Transaction(
                description=description,
                entries=[
                    Entry(
                        account_id=entry.account_id,
                        direction=entry.direction,
                        amount=entry.amount,
                    )
                    for entry in entries
                ],
            )
        )
        await self._audit.record(
            AuditAction.TRANSACTION_POSTED,
            AuditEntityType.TRANSACTION,
            transaction.id,
            {
                "description": description,
                "entries": [
                    {
                        "account_id": str(entry.account_id),
                        "direction": entry.direction.value,
                        "amount": f"{entry.amount:.2f}",
                    }
                    for entry in entries
                ],
            },
        )
        await self._transactions.commit()
        return transaction

    async def get(self, transaction_id: UUID) -> Transaction:
        transaction = await self._transactions.get(transaction_id)
        if transaction is None:
            raise TransactionNotFoundError(transaction_id)
        return transaction

    @staticmethod
    def _ensure_balanced(entries: Sequence[EntryCreate]) -> None:
        debits = sum((e.amount for e in entries if e.direction is EntryDirection.DEBIT), Decimal(0))
        credits = sum(
            (e.amount for e in entries if e.direction is EntryDirection.CREDIT), Decimal(0)
        )
        if debits != credits:
            raise UnbalancedTransactionError(debits, credits)
