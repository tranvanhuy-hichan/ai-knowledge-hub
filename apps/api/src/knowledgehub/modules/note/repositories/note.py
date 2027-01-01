from sqlalchemy import delete, func, select, update

from knowledgehub.common.text import like_pattern
from knowledgehub.modules.note.models.note import Note


class NoteRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def get(self, note_id) -> Note | None:
        async with self._session() as session:
            return await session.get(Note, note_id)

    async def page(self, org_id, user_id, keyword: str, limit: int, offset: int) -> tuple[list, int]:
        conditions = [Note.org_id == org_id, Note.user_id == user_id]
        if keyword:
            conditions.append(Note.search_text.like(like_pattern(keyword)))
        order = (Note.is_pinned.desc(), Note.updated_at.desc(), Note.id)
        statement = select(Note).where(*conditions).order_by(*order).limit(limit).offset(offset)
        count = select(func.count()).select_from(Note).where(*conditions)
        async with self._session() as session:
            return list(await session.scalars(statement)), await session.scalar(count)

    async def insert(self, note: Note) -> Note:
        async with self._session.begin() as session:
            session.add(note)
        return note

    async def update(self, note_id, values: dict) -> None:
        async with self._session.begin() as session:
            await session.execute(update(Note).where(Note.id == note_id).values(**values))

    async def remove(self, note_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(Note).where(Note.id == note_id))
