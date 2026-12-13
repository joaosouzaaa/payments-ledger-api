from uuid import UUID

from ledger.domain.errors.ledger_error import LedgerError


class AccountHasBalanceError(LedgerError):
    def __init__(self, account_id: UUID) -> None:
        super().__init__(f"Account {account_id} has a non-zero balance and cannot be closed.")
        self.account_id = account_id
