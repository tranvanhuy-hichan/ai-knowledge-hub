from sqlalchemy import case, delete, func, or_, select, update
from sqlalchemy.orm import aliased

from knowledgehub.common.text import like_pattern
from knowledgehub.modules.auth.models.user import User
from knowledgehub.modules.task.models.task import Task, TaskFile, TaskUpdate

_URGENCY = case({"urgent": 0, "high": 1}, value=Task.priority, else_=2)


def _with_names():
    assignee, creator = aliased(User), aliased(User)
    return (
        select(Task, assignee.full_name, creator.full_name)
        .outerjoin(assignee, assignee.id == Task.assignee_id)
        .join(creator, creator.id == Task.created_by)
    )


def _named(row) -> Task:
    task, assignee_name, creator_name = row
    task.assignee_name = assignee_name or ""
    task.creator_name = creator_name
    return task


class TaskRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def get(self, task_id) -> Task | None:
        async with self._session() as session:
            row = (await session.execute(_with_names().where(Task.id == task_id))).first()
        return None if row is None else _named(row)

    async def page(self, org_id, only_for, filters: dict, limit: int, offset: int) -> tuple[list, int]:
        """`only_for` limits the list to tasks that person gave or received."""
        conditions = [Task.org_id == org_id]
        if only_for is not None:
            conditions.append(or_(Task.assignee_id == only_for, Task.created_by == only_for))
        if filters.get("state"):
            conditions.append(Task.state == filters["state"])
        if filters.get("assignee_id"):
            conditions.append(Task.assignee_id == filters["assignee_id"])
        if filters.get("keyword"):
            conditions.append(Task.name.ilike(like_pattern(filters["keyword"])))
        statement = (
            _with_names().where(*conditions)
            .order_by(_URGENCY, Task.due_date.asc().nulls_last(), Task.updated_at.desc(), Task.id)
            .limit(limit).offset(offset)
        )
        count = select(func.count()).select_from(Task).where(*conditions)
        async with self._session() as session:
            rows = (await session.execute(statement)).all()
            total = await session.scalar(count)
        return [_named(row) for row in rows], total

    async def insert(self, task: Task, update_: TaskUpdate) -> None:
        async with self._session.begin() as session:
            session.add(task)
            await session.flush()
            update_.task_id = task.id
            session.add(update_)

    async def update(self, task_id, values: dict, update_: TaskUpdate | None = None) -> None:
        async with self._session.begin() as session:
            await session.execute(update(Task).where(Task.id == task_id).values(**values))
            if update_ is not None:
                session.add(update_)

    async def remove(self, task_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(Task).where(Task.id == task_id))

    async def history(self, task_id) -> list:
        statement = (
            select(
                TaskUpdate.id, TaskUpdate.kind, TaskUpdate.progress, TaskUpdate.content,
                TaskUpdate.created_at, User.full_name.label("user_name"),
            )
            .join(User, User.id == TaskUpdate.user_id)
            .where(TaskUpdate.task_id == task_id)
            .order_by(TaskUpdate.created_at.desc())
            .limit(100)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def files(self, task_id) -> list:
        statement = select(TaskFile).where(TaskFile.task_id == task_id).order_by(TaskFile.created_at)
        async with self._session() as session:
            return list(await session.scalars(statement))

    async def get_file(self, file_id) -> TaskFile | None:
        async with self._session() as session:
            return await session.get(TaskFile, file_id)

    async def insert_file(self, file: TaskFile) -> None:
        async with self._session.begin() as session:
            session.add(file)

    async def remove_file(self, file_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(TaskFile).where(TaskFile.id == file_id))
