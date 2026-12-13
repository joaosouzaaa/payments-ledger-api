from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ledger.common.pagination import PageList, PageParameters, paginate
from ledger.db.models import Account
from ledger.db.models.account import UNIQUE_NAME_INDEX
from ledger.domain.errors import AccountNameAlreadyExistsError


class AccountRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, account: Account) -> Account:
        name = account.name
        self._session.add(account)
        try:
            await self._session.flush()
        except IntegrityError as exc:
            await self._session.rollback()
            if UNIQUE_NAME_INDEX in str(exc.orig):
                raise AccountNameAlreadyExistsError(name) from exc
            raise
        await self._session.refresh(account)
        return account

    async def commit(self) -> None:
        await self._session.commit()

    async def get(self, account_id: UUID) -> Account | None:
        return await self._session.get(Account, account_id)

    async def get_for_update(self, account_ids: Sequence[UUID]) -> Sequence[Account]:
        result = await self._session.scalars(
            select(Account)
            .where(Account.id.in_(account_ids))
            .order_by(Account.id)
            .with_for_update()
        )
        return result.all()

    async def list(self, page_parameters: PageParameters) -> PageList[Account]:
        query = select(Account).order_by(Account.created_at, Account.id)
        return await paginate(self._session, query, page_parameters)
