import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser
from knowledgehub.modules.search.schemas.search import HitOut, SearchIn

router = APIRouter(prefix="/api", tags=["search"])


@router.post("/orgs/{org_id}/search", response_model=list[HitOut])
async def search(org_id: uuid.UUID, body: SearchIn, user: CurrentUser, app: AppContainer):
    return await app.search.search(org_id, user.id, body.query, body.kb_ids, body.limit)
