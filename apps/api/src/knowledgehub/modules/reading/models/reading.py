import uuid
from datetime import date, datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified


class ReadRequest(Identified, Base):
    """A document that some people must read and say so. One per document."""

    __tablename__ = "read_requests"
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), unique=True)
    requested_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    due_date: Mapped[date | None]


class ReadReceipt(Base):
    __tablename__ = "read_receipts"
    request_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("read_requests.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), primary_key=True, index=True)
    read_at: Mapped[datetime | None]  # empty: not read yet
