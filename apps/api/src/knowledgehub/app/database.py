from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

# imported so that every table is known before migrations compare the schema
from knowledgehub.modules.audit.models import audit as audit_tables  # noqa: F401
from knowledgehub.modules.auth.models import user as user_tables  # noqa: F401
from knowledgehub.modules.chat.models import conversation as chat_tables  # noqa: F401
from knowledgehub.modules.document.models import document as document_tables  # noqa: F401
from knowledgehub.modules.drafting.models import draft as draft_tables  # noqa: F401
from knowledgehub.modules.ingestion.models import chunk as chunk_tables  # noqa: F401
from knowledgehub.modules.knowledge_base.models import knowledge_base as kb_tables  # noqa: F401
from knowledgehub.modules.note.models import note as note_tables  # noqa: F401
from knowledgehub.modules.notification.models import notification as notification_tables  # noqa: F401
from knowledgehub.modules.organization.models import organization as organization_tables  # noqa: F401
from knowledgehub.modules.reading.models import reading as reading_tables  # noqa: F401
from knowledgehub.modules.task.models import task as task_tables  # noqa: F401
from knowledgehub.modules.wiki.models import wiki as wiki_tables  # noqa: F401


class Database:
    def __init__(self, url: str) -> None:
        self._engine = create_async_engine(url, pool_pre_ping=True)
        self.session = async_sessionmaker(self._engine, expire_on_commit=False)

    async def dispose(self) -> None:
        await self._engine.dispose()
