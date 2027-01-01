import uuid

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified


class AuditLog(Identified, Base):
    __tablename__ = "audit_logs"
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(40))
    kb_id: Mapped[uuid.UUID | None]
    target_name: Mapped[str] = mapped_column(String(255), default="")

    __table_args__ = (Index("ix_audit_org_created", "org_id", "created_at"),)
