import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.dashboard.schemas.dashboard import ActivityOut, DashboardOut, StatisticsOut

router = APIRouter(prefix="/api", tags=["dashboard"])


@router.get("/orgs/{org_id}/dashboard", response_model=DashboardOut)
async def get_dashboard(org_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.dashboard.summary(org_id, user.id)


@router.get("/orgs/{org_id}/activity", response_model=PageOut[ActivityOut])
async def list_activity(
    org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging,
    kind: str = "", person: uuid.UUID | None = None,
):
    return await app.dashboard.activity(org_id, user.id, {"kind": kind, "user_id": person}, paging)


@router.get("/orgs/{org_id}/statistics", response_model=StatisticsOut)
async def get_statistics(org_id: uuid.UUID, user: CurrentUser, app: AppContainer, days: int = 30):
    return await app.statistics.overview(org_id, user.id, days)
