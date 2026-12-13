from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from ledger.domain.enums import EntryDirection

MAX_AMOUNT = Decimal("10000000000")


class EntryCreate(BaseModel):
    account_id: UUID
    direction: EntryDirection
    amount: Annotated[Decimal, Field(gt=0, le=MAX_AMOUNT, max_digits=19, decimal_places=2)]


class TransactionCreate(BaseModel):
    description: Annotated[str, Field(min_length=1, max_length=200)]
    entries: Annotated[list[EntryCreate], Field(min_length=2, max_length=20)]


class EntryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    transaction_id: UUID
    account_id: UUID
    direction: EntryDirection
    amount: Decimal
    created_at: datetime


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    description: str
    created_at: datetime
    entries: list[EntryRead]
