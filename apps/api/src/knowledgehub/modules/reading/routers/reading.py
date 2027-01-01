import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.reading.schemas.reading import ReadingOut, ReadRequestIn, ReadStateOut

router = APIRouter(prefix="/api", tags=["reading"])


@router.get("/orgs/{org_id}/readings", response_model=PageOut[ReadingOut])
async def list_readings(
    org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging, scope: str = "mine",
):
    return await app.readings.list_page(org_id, user.id, scope, paging)


@router.get("/orgs/{org_id}/readings/unread")
async def count_unread(org_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return {"count": await app.readings.unread_count(org_id, user.id)}


@router.get("/documents/{document_id}/reading", response_model=ReadStateOut)
async def get_reading(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.readings.get(document_id, user.id)


@router.post("/documents/{document_id}/reading", status_code=204)
async def ask_to_read(document_id: uuid.UUID, body: ReadRequestIn, user: CurrentUser, app: AppContainer):
    await app.readings.ask(document_id, user.id, body.user_ids, body.due_date)


@router.post("/documents/{document_id}/reading/confirm", status_code=204)
async def confirm_read(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.readings.confirm(document_id, user.id)


@router.post("/documents/{document_id}/reading/remind", status_code=204)
async def remind_unread(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.readings.remind(document_id, user.id)


@router.delete("/documents/{document_id}/reading", status_code=204)
async def cancel_reading(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.readings.cancel(document_id, user.id)
