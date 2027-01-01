import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified, utc_now


class Document(Identified, Base):
    __tablename__ = "documents"
    kb_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("knowledge_bases.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(255))
    search_name: Mapped[str] = mapped_column(String(255))
    extension: Mapped[str] = mapped_column(String(8))
    size_bytes: Mapped[int]
    checksum: Mapped[str] = mapped_column(String(64))
    storage_key: Mapped[str] = mapped_column(String(100))
    page_count: Mapped[int] = mapped_column(default=0)
    status: Mapped[str] = mapped_column(String(16), default="queued")
    error_message: Mapped[str] = mapped_column(String(500), default="")
    uploaded_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    updated_at: Mapped[datetime] = mapped_column(default=utc_now, onupdate=utc_now)
    deleted_at: Mapped[datetime | None]
    wiki_built_at: Mapped[datetime | None]  # empty: the worker still has to make the wiki of this document


Index("ix_documents_kb_created", Document.kb_id, Document.created_at.desc(), Document.id)
Index(
    "uq_documents_kb_checksum", Document.kb_id, Document.checksum,
    unique=True, postgresql_where=text("deleted_at IS NULL"),
)
