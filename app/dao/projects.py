import asyncio
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.exc import IntegrityError

from app.db.base import connection
from app.db.models import User, Project
from app.schemas.project import ProjectInsertSchema
from app.schemas.user import UserSchema, UserAuthSchema, UserSetSchema
from config import config


@connection
async def insert_project(session, user: UserSchema, project_in: ProjectInsertSchema) -> int:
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

