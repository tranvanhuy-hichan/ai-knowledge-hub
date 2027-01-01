import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.notification.schemas.notification import NotificationOut, UnreadOut

router = APIRouter(prefix="/api/orgs/{org_id}/notifications", tags=["notifications"])


@router.get("", response_model=PageOut[NotificationOut])
async def list_notifications(
    org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging, unread: bool = False
):
    return await app.notifications.list_page(org_id, user.id, unread, paging)


@router.get("/unread", response_model=UnreadOut)
async def count_unread(org_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return {"count": await app.notifications.count_unread(org_id, user.id)}


@router.post("/read-all", status_code=204)
async def mark_all_read(org_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.notifications.mark_read(org_id, user.id)


@router.post("/{notification_id}/read", status_code=204)
async def mark_read(org_id: uuid.UUID, notification_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.notifications.mark_read(org_id, user.id, notification_id)
