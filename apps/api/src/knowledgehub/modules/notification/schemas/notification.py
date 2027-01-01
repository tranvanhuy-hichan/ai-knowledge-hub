import uuid
from datetime import datetime

from knowledgehub.common.schema import CamelModel


class NotificationOut(CamelModel):
    id: uuid.UUID
    kind: str
    title: str
    link: str
    actor_name: str
    read_at: datetime | None
    created_at: datetime


class UnreadOut(CamelModel):
    count: int
