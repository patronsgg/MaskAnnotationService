from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.base import connection
from app.db.models import Task, Project
from app.schemas.project import ProjectOutSchema
from app.schemas.task import TaskOutSchema
from app.schemas.user import UserSchema


@connection
async def set_task(session: AsyncSession, project: ProjectOutSchema) -> int:
    task = Task(project_id=project.id, status=True, created_at=datetime.now(timezone.utc))
    session.add(task)
    try:
        await session.flush()
        new_id = task.id
        await session.commit()
        return new_id
    except IntegrityError:
        await session.rollback()
        raise


@connection
async def get_task(session: AsyncSession, task_id: int, user: UserSchema) -> TaskOutSchema:
    res = await session.execute(select(Task).where(Task.id == task_id).options(
            selectinload(Task.project_owner).selectinload(Project.user_owner)
        ))
    task = res.scalar_one_or_none()
    if not task:
        raise ValueError("Not found")

    if task.project_owner.user_owner.id != user.id:
        raise PermissionError("Access denied")
    return TaskOutSchema(id=task.id,
                         project_id=task.project_id,
                         status=task.status,
                         created_at=task.created_at)