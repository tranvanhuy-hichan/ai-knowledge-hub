import logging
from datetime import timedelta

from knowledgehub.common.database import utc_now
from knowledgehub.common.errors import DomainError, Invalid, ModelUnavailable
from knowledgehub.common.ports import Embedder, ObjectStore, TextExtractor
from knowledgehub.common.text import fold
from knowledgehub.modules.document.repositories.document import DocumentRepository
from knowledgehub.modules.ingestion.repositories.job import JobRepository
from knowledgehub.modules.ingestion.services.chunking import split_pages

_MAX_ATTEMPTS = 3
_KEEP_DELETED = timedelta(days=30)
log = logging.getLogger(__name__)


class IngestionService:
    def __init__(
        self,
        jobs: JobRepository,
        documents: DocumentRepository,
        store: ObjectStore,
        extractor: TextExtractor,
        embedder: Embedder,
    ) -> None:
        self._jobs = jobs
        self._documents = documents
        self._store = store
        self._extractor = extractor
        self._embedder = embedder

    async def run_next(self) -> bool:
        """False when there was nothing to do."""
        job = await self._jobs.claim_next()
        if job is None:
            return False
        try:
            await self._process(job)
        except ModelUnavailable as error:
            await self._give_up_or_retry(job, str(error))
        except DomainError as error:
            await self._jobs.fail(job.id, job.document_id, str(error), retry=False)
        except Exception:
            log.exception("could not process document %s", job.document_id)
            await self._give_up_or_retry(job, "Không đọc được tệp")
        return True

    async def purge_deleted(self) -> None:
        for document in await self._documents.deleted_before(utc_now() - _KEEP_DELETED, limit=100):
            await self._store.remove(document.storage_key)
            await self._documents.purge(document.id)

    async def _process(self, job) -> None:
        document = await self._documents.get(job.document_id)
        if document is None:
            await self._jobs.complete(job.id, job.document_id, [], 0)
            return
        data = await self._store.get(document.storage_key)
        pages = await self._extractor.extract(data, document.extension)
        pieces = split_pages(pages)
        if not pieces:
            raise Invalid("Không tìm thấy chữ trong tệp")
        vectors = await self._embedder.embed([text for _, text in pieces])
        chunks = []
        for position, ((page_number, text), vector) in enumerate(zip(pieces, vectors, strict=True)):
            chunks.append({
                "position": position, "page_number": page_number, "content": text,
                "search_text": fold(text), "embedding": vector, "embedding_model": self._embedder.model,
            })
        await self._jobs.complete(job.id, job.document_id, chunks, len(pages))

    async def _give_up_or_retry(self, job, message: str) -> None:
        await self._jobs.fail(job.id, job.document_id, message, retry=job.attempts < _MAX_ATTEMPTS)
