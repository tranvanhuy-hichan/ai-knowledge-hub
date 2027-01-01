import uuid
from datetime import date, datetime

from knowledgehub.common.schema import CamelModel
from knowledgehub.modules.document.schemas.document import DocumentOut


class CountsOut(CamelModel):
    knowledge_bases: int
    documents: int
    conversations: int
    open_tasks: int


class ActivityOut(CamelModel):
    id: uuid.UUID
    user_id: uuid.UUID
    action: str
    target_name: str
    user_name: str
    created_at: datetime


class TallyOut(CamelModel):
    label: str
    value: int


class SizedTallyOut(TallyOut):
    bytes: int


class CitedOut(TallyOut):
    document_id: uuid.UUID


class TrendOut(CamelModel):
    value: int
    previous: int


class TotalsOut(CamelModel):
    documents: int
    total_bytes: int
    documents_added: TrendOut
    questions: TrendOut
    active_users: TrendOut
    actions: TrendOut


class PointOut(CamelModel):
    date: date
    documents: int
    questions: int


class HeatCellOut(CamelModel):
    weekday: int
    hour: int
    value: int


class StatisticsOut(CamelModel):
    days: int
    bucket: str
    totals: TotalsOut
    series: list[PointOut]
    heatmap: list[HeatCellOut]
    by_type: list[TallyOut]
    by_status: list[TallyOut]
    by_knowledge_base: list[SizedTallyOut]
    by_uploader: list[TallyOut]
    by_action: list[TallyOut]
    by_task_state: list[TallyOut]
    top_cited: list[CitedOut]


class DashboardOut(CamelModel):
    counts: CountsOut
    recent_documents: list[DocumentOut]
    activity: list[ActivityOut]
