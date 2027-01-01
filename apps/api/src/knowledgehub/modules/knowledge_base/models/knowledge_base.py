import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified

KB_ROLES = ("viewer", "editor", "manager")  # weakest first
VISIBILITIES = ("organization", "private")
COLORS = ("violet", "blue", "teal", "green", "gold", "orange", "red", "pink")


class KnowledgeBase(Identified, Base):
    __tablename__ = "knowledge_bases"
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(String(500), default="")
    color: Mapped[str] = mapped_column(String(16), default="green")
    visibility: Mapped[str] = mapped_column(String(16), default="private")
    search_name: Mapped[str] = mapped_column(String(120))
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    deleted_at: Mapped[datetime | None]


Index(
    "uq_kb_org_name", KnowledgeBase.org_id, func.lower(KnowledgeBase.name),
    unique=True, postgresql_where=text("deleted_at IS NULL"),
)


class KbMember(Base):
    __tablename__ = "kb_members"
    kb_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("knowledge_bases.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), primary_key=True, index=True)
    role: Mapped[str] = mapped_column(String(16))
