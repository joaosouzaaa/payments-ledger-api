"""Importing this package registers every model on `Base.metadata`.

Add each new model here: Alembic autogenerate only sees imported models.
"""

from ledger.db.models.account import Account
from ledger.db.models.audit_log import AuditLog

__all__ = ["Account", "AuditLog"]
