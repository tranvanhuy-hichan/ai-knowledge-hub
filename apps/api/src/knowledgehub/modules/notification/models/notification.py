import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified


class Notification(Identified, Base):
    __tablename__ = "notifications"
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))  # who is told
    actor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))  # who did it
    kind: Mapped[str] = mapped_column(String(16))  # task, share
    title: Mapped[str] = mapped_column(String(400))
    link: Mapped[str] = mapped_column(String(200))
    read_at: Mapped[datetime | None]

    __table_args__ = (Index("ix_notifications_user", "user_id", "org_id", "created_at"),)
