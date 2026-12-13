from ledger.domain.errors.ledger_error import LedgerError


class AccountNameAlreadyExistsError(LedgerError):
    def __init__(self, name: str) -> None:
        super().__init__(f"An account named '{name}' already exists.")
        self.name = name
