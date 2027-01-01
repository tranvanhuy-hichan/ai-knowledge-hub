import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.wiki.schemas.wiki import (
    WikiGraphOut,
    WikiPageOut,
    WikiRowOut,
    WikiSummaryOut,
)

router = APIRouter(prefix="/api", tags=["wiki"])


@router.get("/orgs/{org_id}/wiki", response_model=PageOut[WikiRowOut])
async def list_wiki(
    org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging, keyword: str = "", kind: str = "",
):
    return await app.wiki.list_page(org_id, user.id, keyword.strip(), kind, paging)


@router.get("/orgs/{org_id}/wiki-names", response_model=list[WikiSummaryOut])
async def wiki_names(org_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.wiki.names(org_id, user.id)


@router.get("/orgs/{org_id}/wiki-graph", response_model=WikiGraphOut)
async def wiki_graph(org_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.wiki.graph(org_id, user.id)


@router.get("/wiki/{page_id}", response_model=WikiPageOut)
async def get_wiki_page(page_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.wiki.get(page_id, user.id)


@router.delete("/wiki/{page_id}", status_code=204)
async def hide_wiki_page(page_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.wiki.hide(page_id, user.id)
