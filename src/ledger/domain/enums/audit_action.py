from enum import StrEnum


class AuditAction(StrEnum):
    ACCOUNT_CREATED = "account.created"
    ACCOUNT_CLOSED = "account.closed"
    TRANSACTION_POSTED = "transaction.posted"
