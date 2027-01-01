import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified, utc_now


class Conversation(Identified, Base):
    __tablename__ = "conversations"
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(200))
    kb_ids: Mapped[list] = mapped_column(ARRAY(UUID(as_uuid=True)), default=list)  # empty: all readable
    updated_at: Mapped[datetime] = mapped_column(default=utc_now)

    __table_args__ = (Index("ix_conversations_user", "user_id", "org_id", "updated_at"),)


class Message(Identified, Base):
    __tablename__ = "messages"
    conversation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"))
    role: Mapped[str] = mapped_column(String(16))  # user, assistant
    content: Mapped[str] = mapped_column(Text)
    model: Mapped[str] = mapped_column(String(64), default="")
    source_kb_ids: Mapped[list] = mapped_column(ARRAY(UUID(as_uuid=True)), default=list)

    __table_args__ = (Index("ix_messages_conversation", "conversation_id", "created_at"),)


class Citation(Identified, Base):
    __tablename__ = "citations"
    message_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("messages.id", ondelete="CASCADE"), index=True)
    marker: Mapped[int]
    document_id: Mapped[uuid.UUID]  # no foreign key: the quote outlives the document
    document_name: Mapped[str] = mapped_column(String(255))
    page_number: Mapped[int]
    quote: Mapped[str] = mapped_column(Text)
