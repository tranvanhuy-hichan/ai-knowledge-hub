from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import defer

from knowledgehub.common.text import like_pattern
from knowledgehub.modules.drafting.models.draft import Draft


class DraftRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def get(self, draft_id) -> Draft | None:
        async with self._session() as session:
            return await session.get(Draft, draft_id)

    async def page(self, org_id, user_id, keyword: str, limit: int, offset: int) -> tuple[list, int]:
        conditions = [Draft.org_id == org_id, Draft.user_id == user_id]
        if keyword:
            conditions.append(Draft.search_text.like(like_pattern(keyword)))
        statement = (
            select(Draft).options(defer(Draft.content)).where(*conditions)
            .order_by(Draft.updated_at.desc(), Draft.id).limit(limit).offset(offset)
        )
        count = select(func.count()).select_from(Draft).where(*conditions)
        async with self._session() as session:
            return list(await session.scalars(statement)), await session.scalar(count)

    async def insert(self, draft: Draft) -> Draft:
        async with self._session.begin() as session:
            session.add(draft)
        return draft

    async def update(self, draft_id, values: dict) -> None:
        async with self._session.begin() as session:
            await session.execute(update(Draft).where(Draft.id == draft_id).values(**values))

    async def remove(self, draft_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(Draft).where(Draft.id == draft_id))
