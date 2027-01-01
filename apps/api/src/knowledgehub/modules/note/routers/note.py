import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.note.schemas.note import NoteIn, NoteOut

router = APIRouter(prefix="/api", tags=["notes"])


@router.get("/orgs/{org_id}/notes", response_model=PageOut[NoteOut])
async def list_notes(org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging, keyword: str = ""):
    return await app.notes.list_page(org_id, user.id, keyword.strip(), paging)


@router.post("/orgs/{org_id}/notes", status_code=201, response_model=NoteOut)
async def create_note(org_id: uuid.UUID, body: NoteIn, user: CurrentUser, app: AppContainer):
    return await app.notes.create(org_id, user.id, body.model_dump())


@router.get("/notes/{note_id}", response_model=NoteOut)
async def get_note(note_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.notes.get(note_id, user.id)


@router.patch("/notes/{note_id}", response_model=NoteOut)
async def update_note(note_id: uuid.UUID, body: NoteIn, user: CurrentUser, app: AppContainer):
    return await app.notes.update(note_id, user.id, body.model_dump())


@router.delete("/notes/{note_id}", status_code=204)
async def delete_note(note_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.notes.delete(note_id, user.id)
