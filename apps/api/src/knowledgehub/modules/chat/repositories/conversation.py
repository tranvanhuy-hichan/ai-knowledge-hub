from sqlalchemy import delete, func, select, update

from knowledgehub.common.database import utc_now
from knowledgehub.modules.chat.models.conversation import Citation, Conversation, Message


class ConversationRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def get(self, conversation_id) -> Conversation | None:
        async with self._session() as session:
            return await session.get(Conversation, conversation_id)

    async def page(self, org_id, user_id, limit: int, offset: int) -> tuple[list, int]:
        conditions = (Conversation.org_id == org_id, Conversation.user_id == user_id)
        statement = (
            select(Conversation).where(*conditions)
            .order_by(Conversation.updated_at.desc(), Conversation.id).limit(limit).offset(offset)
        )
        count = select(func.count()).select_from(Conversation).where(*conditions)
        async with self._session() as session:
            return list(await session.scalars(statement)), await session.scalar(count)

    async def insert(self, conversation: Conversation) -> Conversation:
        async with self._session.begin() as session:
            session.add(conversation)
        return conversation

    async def update(self, conversation_id, values: dict) -> None:
        async with self._session.begin() as session:
            await session.execute(update(Conversation).where(Conversation.id == conversation_id).values(**values))

    async def remove(self, conversation_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(Conversation).where(Conversation.id == conversation_id))

    async def message_page(self, conversation_id, limit: int, offset: int) -> tuple[list, int]:
        """Page 1 holds the newest messages; inside a page they read oldest first."""
        condition = Message.conversation_id == conversation_id
        statement = (
            select(Message).where(condition)
            .order_by(Message.created_at.desc(), Message.id).limit(limit).offset(offset)
        )
        count = select(func.count()).select_from(Message).where(condition)
        async with self._session() as session:
            messages = list(await session.scalars(statement))
            total = await session.scalar(count)
            ids = [message.id for message in messages]
            citations = list(await session.scalars(
                select(Citation).where(Citation.message_id.in_(ids)).order_by(Citation.marker)
            ))
        for message in messages:
            message.citations = [item for item in citations if item.message_id == message.id]
        messages.reverse()
        return messages, total

    async def add_message(self, message: Message, citations: list[Citation]) -> Message:
        async with self._session.begin() as session:
            session.add(message)
            await session.flush()
            for citation in citations:
                citation.message_id = message.id
                session.add(citation)
            await session.execute(
                update(Conversation).where(Conversation.id == message.conversation_id).values(updated_at=utc_now())
            )
        message.citations = citations
        return message
