import uuid
from urllib.parse import quote

from fastapi import APIRouter, Response, UploadFile

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.document.schemas.document import DocumentIn, DocumentOut, SummaryOut

router = APIRouter(prefix="/api", tags=["documents"])


@router.get("/orgs/{org_id}/documents", response_model=PageOut[DocumentOut])
async def list_documents(
    org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging,
    kbId: uuid.UUID | None = None, keyword: str = "", type: str = "", status: str = "", sort: str = "newest",
):
    return await app.documents.list_page(org_id, user.id, kbId, keyword.strip(), type, status, paging, sort)


@router.post("/knowledge-bases/{kb_id}/documents", status_code=201, response_model=DocumentOut)
async def upload_document(kb_id: uuid.UUID, file: UploadFile, user: CurrentUser, app: AppContainer):
    data = await file.read(app.documents.max_bytes + 1)  # one byte more is enough to know it is too big
    return await app.documents.upload(kb_id, user.id, file.filename or "", data)


@router.get("/documents/{document_id}", response_model=DocumentOut)
async def get_document(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.documents.get(document_id, user.id)


@router.patch("/documents/{document_id}", response_model=DocumentOut)
async def update_document(document_id: uuid.UUID, body: DocumentIn, user: CurrentUser, app: AppContainer):
    return await app.documents.update(document_id, user.id, body.name, body.kb_id)


@router.delete("/documents/{document_id}", status_code=204)
async def delete_document(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.documents.delete(document_id, user.id)


@router.get("/documents/{document_id}/file")
async def download_document(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    name, data = await app.documents.download(document_id, user.id)
    headers = {
        "Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}",
        "X-Content-Type-Options": "nosniff",
    }
    return Response(data, media_type="application/octet-stream", headers=headers)


@router.get("/documents/{document_id}/preview")
async def preview_document(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    media_type, data = await app.documents.preview(document_id, user.id)
    return Response(data, media_type=media_type, headers={"X-Content-Type-Options": "nosniff"})


@router.post("/documents/{document_id}/summary", response_model=SummaryOut)
async def summarize_document(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.summaries.summarize(document_id, user.id)


@router.post("/documents/{document_id}/reprocess", status_code=204)
async def reprocess_document(document_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.documents.reprocess(document_id, user.id)
