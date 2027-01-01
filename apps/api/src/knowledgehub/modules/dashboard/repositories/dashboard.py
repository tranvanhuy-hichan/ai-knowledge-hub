from sqlalchemy import func, select

from knowledgehub.modules.chat.models.conversation import Conversation
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.task.models.task import Task


class DashboardRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def counts(self, org_id, user_id, kb_ids: list) -> dict[str, int]:
        documents = select(func.count()).select_from(Document).where(
            Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None)
        )
        conversations = select(func.count()).select_from(Conversation).where(
            Conversation.org_id == org_id, Conversation.user_id == user_id
        )
        open_tasks = select(func.count()).select_from(Task).where(
            Task.org_id == org_id, Task.assignee_id == user_id, Task.state != "done"
        )
        async with self._session() as session:
            return {
                "documents": await session.scalar(documents),
                "conversations": await session.scalar(conversations),
                "open_tasks": await session.scalar(open_tasks),
            }
