import uuid
from urllib.parse import quote

from fastapi import APIRouter, Response, UploadFile

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.task.schemas import task as schemas

router = APIRouter(prefix="/api", tags=["tasks"])


@router.get("/orgs/{org_id}/tasks", response_model=PageOut[schemas.TaskOut])
async def list_tasks(
    org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging,
    state: str = "", keyword: str = "", assignee: uuid.UUID | None = None,
):
    filters = {"state": state, "keyword": keyword.strip(), "assignee_id": assignee}
    return await app.tasks.list_page(org_id, user.id, filters, paging)


@router.post("/orgs/{org_id}/tasks", status_code=201, response_model=schemas.TaskDetailOut)
async def create_task(org_id: uuid.UUID, body: schemas.TaskIn, user: CurrentUser, app: AppContainer):
    return await app.tasks.create(org_id, user.id, body.model_dump())


@router.get("/tasks/{task_id}", response_model=schemas.TaskDetailOut)
async def get_task(task_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.tasks.detail(task_id, user.id)


@router.patch("/tasks/{task_id}", response_model=schemas.TaskDetailOut)
async def update_task(task_id: uuid.UUID, body: schemas.TaskIn, user: CurrentUser, app: AppContainer):
    return await app.tasks.update(task_id, user.id, body.model_dump())


@router.post("/tasks/{task_id}/move", response_model=schemas.TaskDetailOut)
async def move_task(task_id: uuid.UUID, body: schemas.MoveIn, user: CurrentUser, app: AppContainer):
    return await app.tasks.move(task_id, user.id, body.state, body.note)


@router.post("/tasks/{task_id}/progress", response_model=schemas.TaskDetailOut)
async def report_progress(task_id: uuid.UUID, body: schemas.ProgressIn, user: CurrentUser, app: AppContainer):
    return await app.tasks.report_progress(task_id, user.id, body.progress, body.note)


@router.post("/tasks/{task_id}/comments", response_model=schemas.TaskDetailOut)
async def comment(task_id: uuid.UUID, body: schemas.CommentIn, user: CurrentUser, app: AppContainer):
    return await app.tasks.comment(task_id, user.id, body.content)


@router.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.tasks.delete(task_id, user.id)


@router.post("/tasks/{task_id}/files", status_code=201, response_model=schemas.TaskDetailOut)
async def attach_file(task_id: uuid.UUID, file: UploadFile, user: CurrentUser, app: AppContainer):
    # one byte more than allowed is enough to know the file is too large
    data = await file.read(10 * 1024 * 1024 + 1)
    return await app.tasks.attach(task_id, user.id, file.filename or "", data)


@router.get("/tasks/{task_id}/files/{file_id}")
async def download_file(task_id: uuid.UUID, file_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    name, data = await app.tasks.download(task_id, file_id, user.id)
    headers = {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"}
    return Response(data, media_type="application/octet-stream", headers=headers)


@router.delete("/tasks/{task_id}/files/{file_id}", status_code=204)
async def remove_file(task_id: uuid.UUID, file_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.tasks.detach(task_id, file_id, user.id)
