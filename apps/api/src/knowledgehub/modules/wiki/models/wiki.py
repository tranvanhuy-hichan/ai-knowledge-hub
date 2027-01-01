import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified, utc_now

KINDS = ("person", "organization", "place", "project", "other")


class WikiPage(Identified, Base):
    """One subject. What is said about it stays with the documents, which carry the permissions."""

    __tablename__ = "wiki_pages"
    __table_args__ = (UniqueConstraint("org_id", "key", name="uq_wiki_pages_org_key"),)
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(200))
    key: Mapped[str] = mapped_column(String(200))  # the title in lower case, to find the same subject again
    kind: Mapped[str] = mapped_column(String(16))
    is_hidden: Mapped[bool] = mapped_column(default=False)  # hidden rather than deleted, or it would come back
    updated_at: Mapped[datetime] = mapped_column(default=utc_now)


class WikiMention(Base):
    __tablename__ = "wiki_mentions"
    page_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("wiki_pages.id", ondelete="CASCADE"), primary_key=True)
    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    summary: Mapped[str] = mapped_column(Text, default="")  # written by the model from this document only


class DocumentPage(Base):
    """The text of a document with its lines, which the search passages do not keep."""

    __tablename__ = "document_pages"
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True)
    number: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(Text)
