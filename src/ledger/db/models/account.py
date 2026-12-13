import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, Index, Numeric, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from ledger.db.base import Base
from ledger.domain.enums import AccountStatus, AccountType

UNIQUE_NAME_INDEX = "uq_accounts_name_lower"


class Account(Base):
    __tablename__ = "accounts"
    __table_args__ = (Index(UNIQUE_NAME_INDEX, text("lower(name)"), unique=True),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100))
    status: Mapped[AccountStatus] = mapped_column(
        Enum(
            AccountStatus,
            native_enum=False,
            length=20,
            values_callable=lambda e: [m.value for m in e],
        ),
        default=AccountStatus.ACTIVE,
    )
    type: Mapped[AccountType] = mapped_column(
        Enum(
            AccountType,
            native_enum=False,
            length=20,
            values_callable=lambda e: [m.value for m in e],
        ),
        default=AccountType.CUSTOMER,
        server_default=AccountType.CUSTOMER.value,
    )
    overdraft_limit: Mapped[Decimal | None] = mapped_column(
        Numeric(19, 2), default=Decimal(0), server_default=text("0")
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
