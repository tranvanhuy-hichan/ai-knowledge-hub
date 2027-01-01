import json
import uuid

from fastapi import APIRouter, Response
from fastapi.responses import StreamingResponse

from knowledgehub.app.deps import AppContainer, CurrentUser
from knowledgehub.modules.assistant.schemas import assistant as schemas

router = APIRouter(prefix="/api", tags=["assistant"])
_WORD = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _stream(events) -> StreamingResponse:
    async def lines():
        async for name, data in events:
            yield f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

    return StreamingResponse(lines(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})


@router.post("/orgs/{org_id}/drafts/write")
async def write_draft(org_id: uuid.UUID, body: schemas.DraftIn, user: CurrentUser, app: AppContainer):
    return _stream(await app.drafts.prepare(org_id, user.id, body.kind, body.request))


@router.post("/orgs/{org_id}/drafts/rewrite")
async def rewrite_text(org_id: uuid.UUID, body: schemas.RewriteIn, user: CurrentUser, app: AppContainer):
    return _stream(await app.drafts.rewrite(org_id, user.id, body.action, body.text))


@router.post("/drafts/word")
async def export_word(body: schemas.WordIn, user: CurrentUser, app: AppContainer):
    return Response(await app.drafts.to_word(body.content), media_type=_WORD)


@router.post("/documents/compare", response_model=schemas.CompareOut)
async def compare_documents(body: schemas.CompareIn, user: CurrentUser, app: AppContainer):
    return await app.comparisons.compare(body.first_id, body.second_id, user.id)
