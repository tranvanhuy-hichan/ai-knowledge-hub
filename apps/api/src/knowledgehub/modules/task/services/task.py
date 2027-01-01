import uuid
from datetime import date

from knowledgehub.common.database import utc_now
from knowledgehub.common.errors import Invalid, NotFound, PermissionDenied
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.common.ports import ObjectStore
from knowledgehub.common.text import require_text
from knowledgehub.modules.audit.repositories.audit import AuditRepository
from knowledgehub.modules.notification.services.notification import NotificationService
from knowledgehub.modules.organization.models.organization import ADMIN_ROLES
from knowledgehub.modules.organization.services.organization import OrganizationService
from knowledgehub.modules.task.models.task import PRIORITIES, Task, TaskFile, TaskUpdate
from knowledgehub.modules.task.repositories.task import TaskRepository
from knowledgehub.modules.task.services import rules

_MAX_TEXT = 10_000
_MAX_FILES = 10
_MAX_FILE_BYTES = 10 * 1024 * 1024


class TaskService:
    def __init__(
        self,
        repository: TaskRepository,
        organizations: OrganizationService,
        notifications: NotificationService,
        audit: AuditRepository,
        store: ObjectStore,
    ) -> None:
        self._repository = repository
        self._organizations = organizations
        self._notifications = notifications
        self._audit = audit
        self._store = store

    async def list_page(self, org_id, user_id, filters: dict, pagination: Pagination) -> Page:
        role = await self._organizations.require_member(org_id, user_id)
        only_for = None if role in ADMIN_ROLES else user_id
        items, total = await self._repository.page(
            org_id, only_for, filters, pagination.page_size, pagination.offset
        )
        for task in items:
            _describe(task, user_id, role)
        return make_page(items, total, pagination)

    async def detail(self, task_id, user_id) -> Task:
        task = await self._require(task_id, user_id)
        task.history = await self._repository.history(task_id)
        task.files = await self._repository.files(task_id)
        return task

    async def create(self, org_id, user_id, fields: dict) -> Task:
        role = await self._organizations.require_member(org_id, user_id)
        values = await self._clean(org_id, user_id, role, fields)
        task = Task(id=uuid.uuid4(), org_id=org_id, created_by=user_id, **values)
        await self._repository.insert(task, TaskUpdate(user_id=user_id, kind="created", content=""))
        await self._audit.add(org_id, user_id, "task.created", target_name=task.name)
        await self._tell(task, user_id, {task.assignee_id}, f"giao cho bạn việc “{task.name}”")
        return await self.detail(task.id, user_id)

    async def update(self, task_id, user_id, fields: dict) -> Task:
        task = await self._require(task_id, user_id)
        if not task.can_edit:
            raise PermissionDenied("Chỉ người giao việc hoặc quản trị được sửa")
        role = await self._organizations.require_member(task.org_id, user_id)
        values = await self._clean(task.org_id, user_id, role, fields)
        values["updated_at"] = utc_now()
        await self._repository.update(task_id, values)
        if values["assignee_id"] != task.assignee_id:
            await self._tell(task, user_id, {values["assignee_id"]}, f"giao cho bạn việc “{values['name']}”")
        return await self.detail(task_id, user_id)

    async def move(self, task_id, user_id, target: str, note: str) -> Task:
        task = await self._require(task_id, user_id)
        if target not in task.moves:
            raise PermissionDenied("Bạn không chuyển việc này sang cột đó được")
        note = note.strip()[:_MAX_TEXT]
        question = rules.needs_note(task.state, target, task.assignee_id == user_id)
        if question and not note:
            raise Invalid(f"{question} không được để trống")
        values = {"state": target, "updated_at": utc_now()}
        if target == "done":
            values["progress"] = 100
        label = rules.STATE_LABELS[target]
        content = f"{rules.STATE_LABELS[task.state]} → {label}"
        if note:
            content = f"{content}\n{note}"
        await self._repository.update(
            task_id, values, TaskUpdate(task_id=task_id, user_id=user_id, kind="moved", content=content)
        )
        if target == "done":
            await self._audit.add(task.org_id, user_id, "task.completed", target_name=task.name)
        await self._tell(task, user_id, _parties(task), f"chuyển việc “{task.name}” sang {label}")
        return await self.detail(task_id, user_id)

    async def report_progress(self, task_id, user_id, progress: int, note: str) -> Task:
        task = await self._require(task_id, user_id)
        if not (task.can_edit or task.assignee_id == user_id):
            raise PermissionDenied("Chỉ người nhận việc được cập nhật tiến độ")
        if task.state not in ("todo", "doing"):
            raise Invalid("Việc đã báo xong, không cập nhật tiến độ được")
        if not task.progress < progress <= 100:
            raise Invalid(f"Tiến độ mới phải lớn hơn {task.progress}% và không quá 100%")
        note = require_text(note, _MAX_TEXT, "Công việc đã làm")
        values = {"progress": progress, "state": "doing", "updated_at": utc_now()}
        entry = TaskUpdate(task_id=task_id, user_id=user_id, kind="progress", progress=progress, content=note)
        await self._repository.update(task_id, values, entry)
        await self._tell(task, user_id, _parties(task), f"cập nhật việc “{task.name}” lên {progress}%")
        return await self.detail(task_id, user_id)

    async def comment(self, task_id, user_id, content: str) -> Task:
        task = await self._require(task_id, user_id)
        content = require_text(content, _MAX_TEXT, "Trao đổi")
        entry = TaskUpdate(task_id=task_id, user_id=user_id, kind="comment", content=content)
        await self._repository.update(task_id, {"updated_at": utc_now()}, entry)
        await self._tell(task, user_id, _parties(task), f"trao đổi trong việc “{task.name}”")
        return await self.detail(task_id, user_id)

    async def delete(self, task_id, user_id) -> None:
        task = await self._require(task_id, user_id)
        if not task.can_edit:
            raise PermissionDenied("Chỉ người giao việc hoặc quản trị được xóa")
        files = await self._repository.files(task_id)
        await self._repository.remove(task_id)
        for file in files:
            await self._store.remove(file.storage_key)

    async def attach(self, task_id, user_id, filename: str, data: bytes) -> Task:
        await self._require(task_id, user_id)
        name = require_text(filename.replace("\\", "/").rsplit("/", 1)[-1], 255, "Tên tệp")
        if not data or len(data) > _MAX_FILE_BYTES:
            raise Invalid("Tệp phải có nội dung và không quá 10 MB")
        if len(await self._repository.files(task_id)) >= _MAX_FILES:
            raise Invalid(f"Mỗi việc đính kèm tối đa {_MAX_FILES} tệp")
        key = f"tasks/{uuid.uuid4().hex}"
        await self._store.put(key, data)
        await self._repository.insert_file(
            TaskFile(task_id=task_id, user_id=user_id, name=name, size_bytes=len(data), storage_key=key)
        )
        return await self.detail(task_id, user_id)

    async def download(self, task_id, file_id, user_id) -> tuple[str, bytes]:
        await self._require(task_id, user_id)
        file = await self._require_file(task_id, file_id)
        return file.name, await self._store.get(file.storage_key)

    async def detach(self, task_id, file_id, user_id) -> None:
        task = await self._require(task_id, user_id)
        file = await self._require_file(task_id, file_id)
        if not (task.can_edit or file.user_id == user_id):
            raise PermissionDenied("Chỉ người gửi tệp hoặc người giao việc được gỡ")
        await self._repository.remove_file(file_id)
        await self._store.remove(file.storage_key)

    async def _require(self, task_id, user_id) -> Task:
        task = await self._repository.get(task_id)
        if task is None:
            raise NotFound("Không tìm thấy công việc")
        role = await self._organizations.require_member(task.org_id, user_id)
        # someone else's task looks the same as one that does not exist
        if role not in ADMIN_ROLES and user_id not in _parties(task):
            raise NotFound("Không tìm thấy công việc")
        _describe(task, user_id, role)
        return task

    async def _require_file(self, task_id, file_id) -> TaskFile:
        file = await self._repository.get_file(file_id)
        if file is None or file.task_id != task_id:
            raise NotFound("Không tìm thấy tệp")
        return file

    async def _clean(self, org_id, user_id, role: str, fields: dict) -> dict:
        assignee_id = fields.get("assignee_id") or user_id
        if assignee_id != user_id:
            if role not in ADMIN_ROLES:
                raise PermissionDenied("Chỉ quản trị giao việc cho người khác")
            await self._organizations.require_member(org_id, assignee_id)
        priority = fields.get("priority") or "normal"
        if priority not in PRIORITIES:
            raise Invalid("Mức độ không hợp lệ")
        due_date: date | None = fields.get("due_date")
        return {
            "name": require_text(fields.get("name", ""), 200, "Tên công việc"),
            "description": fields.get("description", "").strip()[:_MAX_TEXT],
            "assignee_id": assignee_id,
            "priority": priority,
            "due_date": due_date,
        }

    async def _tell(self, task: Task, actor_id, recipients: set, what: str) -> None:
        await self._notifications.send(task.org_id, actor_id, recipients, "task", what, f"/tasks?task={task.id}")


def _parties(task: Task) -> set:
    return {task.created_by, task.assignee_id}


def _describe(task: Task, user_id, role: str) -> None:
    """Adds what this person may do, so the screen offers only that."""
    is_assignee = task.assignee_id == user_id
    task.can_edit = role in ADMIN_ROLES or task.created_by == user_id
    task.moves = rules.allowed_moves(task.state, task.can_edit, is_assignee)
    task.note_prompts = {
        target: prompt for target in task.moves if (prompt := rules.needs_note(task.state, target, is_assignee))
    }
