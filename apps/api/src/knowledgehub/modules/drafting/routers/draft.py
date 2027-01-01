import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.drafting.schemas import draft as schemas

router = APIRouter(prefix="/api", tags=["drafts"])


@router.get("/orgs/{org_id}/drafts", response_model=PageOut[schemas.DraftSummaryOut])
async def list_drafts(org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging, keyword: str = ""):
    return await app.saved_drafts.list_page(org_id, user.id, keyword.strip(), paging)


@router.post("/orgs/{org_id}/drafts", status_code=201, response_model=schemas.DraftOut)
async def create_draft(org_id: uuid.UUID, body: schemas.DraftCreateIn, user: CurrentUser, app: AppContainer):
    return await app.saved_drafts.create(org_id, user.id, body.title, body.kind, body.content)


@router.get("/drafts/{draft_id}", response_model=schemas.DraftOut)
async def get_draft(draft_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.saved_drafts.get(draft_id, user.id)


@router.patch("/drafts/{draft_id}", response_model=schemas.DraftOut)
async def update_draft(draft_id: uuid.UUID, body: schemas.DraftUpdateIn, user: CurrentUser, app: AppContainer):
    return await app.saved_drafts.update(draft_id, user.id, body.title, body.content)


@router.delete("/drafts/{draft_id}", status_code=204)
async def delete_draft(draft_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.saved_drafts.delete(draft_id, user.id)
