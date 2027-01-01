"""Composition root: the only place that knows which adapter sits behind each port."""

from dataclasses import dataclass

from knowledgehub.app.database import Database
from knowledgehub.app.settings import Settings
from knowledgehub.common.ports import ChatModel, Embedder
from knowledgehub.integrations.docproc import DocumentTextExtractor
from knowledgehub.integrations.email import ConsoleEmailSender, SmtpEmailSender
from knowledgehub.integrations.google_identity import GoogleIdentityVerifier
from knowledgehub.integrations.llm import OpenAIChatModel, OpenAIEmbedder
from knowledgehub.integrations.rerank import HttpReranker
from knowledgehub.integrations.storage import LocalStore, MinioStore
from knowledgehub.integrations.word import DocxWriter
from knowledgehub.modules.assistant.services.compare import CompareService
from knowledgehub.modules.assistant.services.draft import DraftService
from knowledgehub.modules.audit.repositories.audit import AuditRepository
from knowledgehub.modules.auth.repositories.user import UserRepository
from knowledgehub.modules.auth.services.auth import AuthService
from knowledgehub.modules.chat.repositories.conversation import ConversationRepository
from knowledgehub.modules.chat.services.answer import AnswerService
from knowledgehub.modules.chat.services.conversation import ConversationService
from knowledgehub.modules.dashboard.repositories.dashboard import DashboardRepository
from knowledgehub.modules.dashboard.repositories.statistics import StatisticsRepository
from knowledgehub.modules.dashboard.services.dashboard import DashboardService
from knowledgehub.modules.dashboard.services.statistics import StatisticsService
from knowledgehub.modules.document.repositories.document import DocumentRepository
from knowledgehub.modules.document.services.document import DocumentService
from knowledgehub.modules.document.services.summary import SummaryService
from knowledgehub.modules.drafting.repositories.draft import DraftRepository
from knowledgehub.modules.drafting.services.draft import SavedDraftService
from knowledgehub.modules.ingestion.repositories.chunk import ChunkRepository
from knowledgehub.modules.ingestion.repositories.job import JobRepository
from knowledgehub.modules.ingestion.services.ingestion import IngestionService
from knowledgehub.modules.ingestion.services.reindex import ReindexService
from knowledgehub.modules.knowledge_base.repositories.knowledge_base import KnowledgeBaseRepository
from knowledgehub.modules.knowledge_base.services.access import AccessService
from knowledgehub.modules.knowledge_base.services.knowledge_base import KnowledgeBaseService
from knowledgehub.modules.note.repositories.note import NoteRepository
from knowledgehub.modules.note.services.note import NoteService
from knowledgehub.modules.notification.repositories.notification import NotificationRepository
from knowledgehub.modules.notification.services.notification import NotificationService
from knowledgehub.modules.organization.repositories.organization import OrganizationRepository
from knowledgehub.modules.organization.services.account import AccountService
from knowledgehub.modules.organization.services.organization import OrganizationService
from knowledgehub.modules.reading.repositories.reading import ReadingRepository
from knowledgehub.modules.reading.services.reading import ReadingService
from knowledgehub.modules.search.repositories.search import SearchRepository
from knowledgehub.modules.search.services.search import SearchService
from knowledgehub.modules.task.repositories.task import TaskRepository
from knowledgehub.modules.task.services.task import TaskService
from knowledgehub.modules.wiki.repositories.build import WikiBuildRepository
from knowledgehub.modules.wiki.repositories.wiki import WikiRepository
from knowledgehub.modules.wiki.services.builder import WikiBuilder
from knowledgehub.modules.wiki.services.wiki import WikiService


@dataclass
class Container:
    settings: Settings
    database: Database
    users: UserRepository
    auth: AuthService
    organizations: OrganizationService
    accounts: AccountService
    notifications: NotificationService
    knowledge_bases: KnowledgeBaseService
    documents: DocumentService
    summaries: SummaryService
    drafts: DraftService
    saved_drafts: SavedDraftService
    statistics: StatisticsService
    comparisons: CompareService
    ingestion: IngestionService
    reindex: ReindexService
    search: SearchService
    conversations: ConversationService
    answers: AnswerService
    dashboard: DashboardService
    notes: NoteService
    tasks: TaskService
    wiki: WikiService
    readings: ReadingService
    wiki_builder: WikiBuilder


def build_container(
    settings: Settings, embedder: Embedder | None = None, model: ChatModel | None = None
) -> Container:
    """Tests pass their own embedder and model."""
    database = Database(settings.database_url)
    session = database.session
    embedder = embedder or _build_embedder(settings)
    model = model or OpenAIChatModel(
        settings.llm_base_url, settings.llm_model, settings.llm_api_key, settings.llm_reasoning_effort
    )
    store = _build_store(settings)
    mailer = _build_mailer(settings)
    identity = GoogleIdentityVerifier(settings.google_client_id) if settings.google_client_id else None

    users = UserRepository(session)
    audit = AuditRepository(session)
    organization_repository = OrganizationRepository(session)
    organizations = OrganizationService(organization_repository, users, audit, mailer, settings.app_url)
    notifications = NotificationService(NotificationRepository(session))
    shows_dev_code = isinstance(mailer, ConsoleEmailSender)
    auth = AuthService(users, organizations, mailer, identity, settings.jwt_secret, shows_dev_code)

    kb_repository = KnowledgeBaseRepository(session)
    access = AccessService(kb_repository, organizations)
    knowledge_bases = KnowledgeBaseService(kb_repository, access, organizations, audit, notifications)
    document_repository = DocumentRepository(session)
    max_bytes = settings.max_upload_mb * 1024 * 1024
    documents = DocumentService(document_repository, access, store, audit, DocumentTextExtractor(), max_bytes)
    ingestion = IngestionService(
        JobRepository(session), document_repository, store, DocumentTextExtractor(), embedder
    )
    reranker = HttpReranker(settings.rerank_url) if settings.rerank_url else None
    search = SearchService(
        SearchRepository(session), access, embedder, settings.min_similarity, reranker, settings.rerank_min_score
    )
    conversation_repository = ConversationRepository(session)
    conversations = ConversationService(conversation_repository, search)

    return Container(
        settings=settings,
        database=database,
        users=users,
        auth=auth,
        organizations=organizations,
        notifications=notifications,
        accounts=AccountService(organizations, organization_repository, users, kb_repository, audit, notifications),
        knowledge_bases=knowledge_bases,
        documents=documents,
        drafts=DraftService(search, model, DocxWriter()),
        saved_drafts=SavedDraftService(DraftRepository(session), organizations),
        statistics=StatisticsService(StatisticsRepository(session), access),
        comparisons=CompareService(documents, document_repository, model),
        summaries=SummaryService(documents, document_repository, model),
        ingestion=ingestion,
        reindex=ReindexService(ChunkRepository(session), embedder),
        search=search,
        conversations=conversations,
        answers=AnswerService(conversations, conversation_repository, search, model),
        dashboard=DashboardService(DashboardRepository(session), document_repository, audit, access, organizations),
        notes=NoteService(NoteRepository(session), organizations),
        tasks=TaskService(TaskRepository(session), organizations, notifications, audit, store),
        readings=ReadingService(ReadingRepository(session), documents, access, notifications, audit),
        wiki=WikiService(WikiRepository(session), access, organizations),
        wiki_builder=WikiBuilder(WikiBuildRepository(session), store, DocumentTextExtractor(), model),
    )


def _build_embedder(settings: Settings) -> OpenAIEmbedder:
    base_url = settings.embedding_base_url or settings.llm_base_url
    return OpenAIEmbedder(
        base_url, settings.embedding_model, settings.embedding_api_key, settings.embedding_query_instruction
    )


def _build_store(settings: Settings) -> LocalStore | MinioStore:
    if settings.storage_adapter == "minio":
        return MinioStore(
            settings.minio_endpoint, settings.minio_access_key, settings.minio_secret_key,
            settings.minio_bucket, settings.minio_secure,
        )
    return LocalStore(settings.data_dir)


def _build_mailer(settings: Settings) -> ConsoleEmailSender | SmtpEmailSender:
    if settings.email_adapter == "smtp":
        return SmtpEmailSender(
            settings.smtp_host, settings.smtp_port, settings.smtp_username, settings.smtp_password
        )
    return ConsoleEmailSender()
