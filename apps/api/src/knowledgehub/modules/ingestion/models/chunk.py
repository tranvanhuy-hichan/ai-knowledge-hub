import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import ForeignKey, Index, String, Text, func, literal_column
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified

EMBEDDING_SIZE = 1024  # bge-m3; a model of another size needs a migration


class Chunk(Identified, Base):
    __tablename__ = "chunks"
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    kb_id: Mapped[uuid.UUID] = mapped_column(index=True)  # repeated so that search filters by it directly
    position: Mapped[int]
    page_number: Mapped[int]
    content: Mapped[str] = mapped_column(Text)
    search_text: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list] = mapped_column(Vector(EMBEDDING_SIZE))
    embedding_model: Mapped[str] = mapped_column(String(64))


Index(
    "ix_chunks_embedding", Chunk.embedding,
    postgresql_using="hnsw", postgresql_ops={"embedding": "vector_cosine_ops"},
)
Index("ix_chunks_words", func.to_tsvector(literal_column("'simple'"), Chunk.search_text), postgresql_using="gin")


class IngestionJob(Identified, Base):
    __tablename__ = "ingestion_jobs"
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="queued")  # queued, running, done, failed
    attempts: Mapped[int] = mapped_column(default=0)
    locked_at: Mapped[datetime | None]
    error_message: Mapped[str] = mapped_column(String(500), default="")

    __table_args__ = (Index("ix_jobs_status_created", "status", "created_at"),)
