from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from ledger.domain.enums import AccountStatus, AccountType
from ledger.schemas.transaction_schemas import MAX_AMOUNT

AccountName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class AccountCreate(BaseModel):
    name: AccountName
    overdraft_limit: Annotated[
        Decimal, Field(ge=0, le=MAX_AMOUNT, max_digits=19, decimal_places=2)
    ] = Decimal(0)


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    status: AccountStatus
    type: AccountType
    overdraft_limit: Decimal | None
    created_at: datetime


class BalanceRead(BaseModel):
    account_id: UUID
    balance: Decimal
