from collections.abc import Sequence
from decimal import Decimal
from uuid import UUID

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ledger.common.pagination import PageList, PageParameters, paginate
from ledger.db.models import Entry
from ledger.domain.enums import EntryDirection


class EntryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def balances(self, account_ids: Sequence[UUID]) -> dict[UUID, Decimal]:
        signed_amount = case(
            (Entry.direction == EntryDirection.CREDIT, Entry.amount),
            else_=-Entry.amount,
        )
        rows = await self._session.execute(
            select(Entry.account_id, func.sum(signed_amount))
            .where(Entry.account_id.in_(account_ids))
            .group_by(Entry.account_id)
        )
        return {account_id: Decimal(total) for account_id, total in rows.all()}

    async def list_by_account(
        self, account_id: UUID, page_parameters: PageParameters
    ) -> PageList[Entry]:
        query = (
            select(Entry)
            .where(Entry.account_id == account_id)
            .order_by(Entry.created_at.desc(), Entry.id)
        )
        return await paginate(self._session, query, page_parameters)
