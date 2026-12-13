from uuid import UUID

from ledger.domain.errors.ledger_error import LedgerError


class AccountClosedError(LedgerError):
    def __init__(self, account_id: UUID) -> None:
        super().__init__(f"Account {account_id} is closed.")
        self.account_id = account_id
