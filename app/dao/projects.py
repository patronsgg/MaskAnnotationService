import asyncio
from datetime import datetime, timezone

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import connection
from app.db.models import Project
from app.schemas.project import ProjectInsertSchema, ProjectOutSchema
from app.schemas.user import UserSchema
from config import config


@connection
async def insert_project(session: AsyncSession, user: UserSchema, project_in: ProjectInsertSchema) -> int:
    project_check = await session.scalar(select(Project).filter(Project.name == project_in.name))
    if project_check:
       raise ValueError("Name busy")
    new_project = Project(name=project_in.name,
            description=project_in.description,
            local_path=str(config.local_path / "local_dirs" / project_in.name.replace(" ", "_")),
            user_id=user.id,
            created_at=datetime.now(timezone.utc))

    session.add(new_project)
    try:
        await session.flush()
        new_id = new_project.id
        await session.commit()
        return new_id
    except IntegrityError:
        await session.rollback()
        raise


@connection
async def get_projects_db(session: AsyncSession, user: UserSchema) -> list[ProjectOutSchema]:
    project_check = (await session.execute(select(Project).filter(Project.user_id == user.id))).scalars().all()
    out = []
    for x in project_check:
        out.append(ProjectOutSchema(
            id=x.id,
            name=x.name,
            description=x.description,
            local_path=x.local_path,
            created_at=x.created_at
        ))
    return out


@connection
async def get_project_db(session: AsyncSession, user: UserSchema, project_id: int) -> ProjectOutSchema | None:
    res = await session.execute(select(Project).
                                          filter(Project.user_id == user.id, Project.id == project_id))
    project = res.scalar_one_or_none()
    if not project:
        return None
    return ProjectOutSchema(
            id=project.id,
            name=project.name,
            description=project.description,
            local_path=project.local_path,
            created_at=project.created_at
        )


@connection
async def del_project_db(session: AsyncSession, user: UserSchema, project_id: int) -> bool:
    res = await session.execute(select(Project).
                                          filter(Project.user_id == user.id, Project.id == project_id))
    project = res.scalar_one_or_none()
    if not project:
        return False
    await session.delete(project)
    await session.commit()
    return True
