import json
import uuid

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.chat.schemas import chat as schemas

router = APIRouter(prefix="/api", tags=["chat"])


@router.get("/orgs/{org_id}/conversations", response_model=PageOut[schemas.ConversationOut])
async def list_conversations(org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging):
    return await app.conversations.list_page(org_id, user.id, paging)


@router.post("/orgs/{org_id}/conversations", status_code=201, response_model=schemas.ConversationOut)
async def create_conversation(
    org_id: uuid.UUID, body: schemas.ConversationIn, user: CurrentUser, app: AppContainer
):
    return await app.conversations.create(org_id, user.id, body.title, body.kb_ids)


@router.get("/conversations/{conversation_id}", response_model=schemas.ConversationOut)
async def get_conversation(conversation_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.conversations.require_own(conversation_id, user.id)


@router.patch("/conversations/{conversation_id}", response_model=schemas.ConversationOut)
async def update_conversation(
    conversation_id: uuid.UUID, body: schemas.ConversationIn, user: CurrentUser, app: AppContainer
):
    return await app.conversations.update(conversation_id, user.id, body.title, body.kb_ids)


@router.delete("/conversations/{conversation_id}", status_code=204)
async def delete_conversation(conversation_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.conversations.delete(conversation_id, user.id)


@router.get("/conversations/{conversation_id}/messages", response_model=PageOut[schemas.MessageOut])
async def list_messages(conversation_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging):
    return await app.conversations.list_messages(conversation_id, user.id, paging)


@router.post("/conversations/{conversation_id}/messages")
async def ask(conversation_id: uuid.UUID, body: schemas.QuestionIn, user: CurrentUser, app: AppContainer):
    events = await app.answers.prepare(conversation_id, user.id, body.content, body.document_id)

    async def stream():
        async for name, data in events:
            yield f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})
