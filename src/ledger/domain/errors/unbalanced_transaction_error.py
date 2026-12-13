from decimal import Decimal

from ledger.domain.errors.ledger_error import LedgerError


class UnbalancedTransactionError(LedgerError):
    def __init__(self, debits: Decimal, credits: Decimal) -> None:
        super().__init__(f"Debits ({debits}) must equal credits ({credits}).")
        self.debits = debits
        self.credits = credits
