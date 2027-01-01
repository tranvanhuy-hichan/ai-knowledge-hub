from datetime import timedelta

from sqlalchemy import delete, or_, select, update

from knowledgehub.common.database import utc_now
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.ingestion.models.chunk import Chunk, IngestionJob

_STUCK_AFTER = timedelta(minutes=30)  # longer than the OCR of the longest scan


class JobRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def claim_next(self) -> IngestionJob | None:
        """SKIP LOCKED lets several workers take different jobs without waiting for each other."""
        now = utc_now()
        waiting = or_(
            IngestionJob.status == "queued",
            (IngestionJob.status == "running") & (IngestionJob.locked_at < now - _STUCK_AFTER),
        )
        statement = (
            select(IngestionJob).where(waiting).order_by(IngestionJob.created_at)
            .limit(1).with_for_update(skip_locked=True)
        )
        async with self._session.begin() as session:
            job = await session.scalar(statement)
            if job is None:
                return None
            job.status = "running"
            job.attempts += 1
            job.locked_at = now
            await session.execute(
                update(Document).where(Document.id == job.document_id).values(status="processing")
            )
        return job

    async def complete(self, job_id, document_id, chunks: list[dict], page_count: int) -> None:
        """Replaces the old chunks, so running a job twice never duplicates them."""
        async with self._session.begin() as session:
            document = await session.get(Document, document_id, with_for_update=True)
            await session.execute(delete(Chunk).where(Chunk.document_id == document_id))
            if document is not None and document.deleted_at is None:
                session.add_all(Chunk(document_id=document_id, kb_id=document.kb_id, **item) for item in chunks)
                document.status = "ready"
                document.page_count = page_count
                document.error_message = ""
                document.wiki_built_at = None
            await session.execute(update(IngestionJob).where(IngestionJob.id == job_id).values(status="done"))

    async def fail(self, job_id, document_id, message: str, retry: bool) -> None:
        job_status = "queued" if retry else "failed"
        document_status = "queued" if retry else "failed"
        async with self._session.begin() as session:
            await session.execute(
                update(IngestionJob).where(IngestionJob.id == job_id)
                .values(status=job_status, error_message=message)
            )
            await session.execute(
                update(Document).where(Document.id == document_id)
                .values(status=document_status, error_message=message)
            )
