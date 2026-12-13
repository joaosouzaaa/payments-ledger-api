from uuid import UUID

from fastapi import APIRouter, status

from ledger.api.deps import TransactionServiceDep
from ledger.schemas.transaction_schemas import TransactionCreate, TransactionRead

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def post_transaction(
    body: TransactionCreate, service: TransactionServiceDep
) -> TransactionRead:
    transaction = await service.post(body.description, body.entries)
    return TransactionRead.model_validate(transaction)


@router.get("/{transaction_id}", response_model=TransactionRead)
async def get_transaction(transaction_id: UUID, service: TransactionServiceDep) -> TransactionRead:
    return TransactionRead.model_validate(await service.get(transaction_id))
