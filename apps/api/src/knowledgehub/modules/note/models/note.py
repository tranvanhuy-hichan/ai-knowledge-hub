import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified, utc_now

NOTE_COLORS = ("", "violet", "blue", "teal", "green", "gold", "orange", "red", "pink")


class Note(Identified, Base):
    __tablename__ = "notes"
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text, default="")  # HTML from the editor, or plain text of older notes
    is_pinned: Mapped[bool] = mapped_column(default=False)
    color: Mapped[str] = mapped_column(String(16), default="")
    search_text: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(default=utc_now)

    __table_args__ = (Index("ix_notes_owner", "user_id", "org_id", "updated_at"),)
