import asyncio
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette import status

from app.db.base import connection
from app.db.models import User, Project, Image
from app.schemas.image import ImageOutSchema
from app.schemas.project import ProjectInsertSchema, ProjectOutSchema
from app.schemas.user import UserSchema
from config import config


@connection
async def insert_image(session: AsyncSession, project: ProjectOutSchema, paths: dict[str, str]) -> int:
    new_image = Image(image_path=paths["image_path"],
          mask_path=paths["mask_path"],
          project_id=project.id,
          created_at=datetime.now(timezone.utc))

    session.add(new_image)
    try:
        await session.flush()
        new_id = new_image.id
        await session.commit()
        return new_id
    except IntegrityError:
        await session.rollback()
        raise


@connection
async def get_images(session: AsyncSession, project: ProjectOutSchema) -> list[ImageOutSchema]:
    res = await session.execute(select(Project).
                                    filter(Project.id == project.id).
                                    options(selectinload(Project.images_in_project)))
    project_db = res.scalar_one_or_none()
    if project_db:
        return [ImageOutSchema(
            id=x.id,
            image_path=x.image_path,
            mask_path=x.mask_path,
            project_id=x.project_id,
            created_at=x.created_at
        )
            for x in project_db.images_in_project]
    return []


@connection
async def get_image(session: AsyncSession, user: UserSchema, image_id: int) -> ImageOutSchema:
    res = await session.execute(select(Image).filter(Image.id == image_id))
    image = res.scalar_one_or_none()
    if image:
        res_second = await session.execute(select(Project).
                                           where(Project.id == image.project_id,
                                                  Project.user_id == user.id))
        project = res_second.scalar_one_or_none()
        if not project:
            raise PermissionError("Not access")
        return ImageOutSchema(
            id=image.id,
            image_path=image.image_path,
            mask_path=image.mask_path,
            project_id=image.project_id,
            created_at=image.created_at
        )
    raise ValueError("Not found")