import asyncio

from sqlalchemy import select, delete
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.db.base import connection
from app.db.models import User, Class, Project
from app.schemas.classes import ClassesInSchema, ClassesOutSchema
from app.schemas.project import ProjectOutSchema
from app.schemas.user import UserSchema, UserAuthSchema, UserSetSchema


@connection
async def insert_classes(session, project: ProjectOutSchema, classes: list[ClassesInSchema]) -> list[ClassesOutSchema]:
    projects = await session.scalar(select(Project)
                                   .filter(Project.id == project.id)
                                   .options(selectinload(Project.classes_in_project)))
    for x in classes:
        new_class = Class(name=x.name, red=x.red, green=x.green, blue=x.blue)
        projects.classes_in_project.append(new_class)
    try:
        list_out = []
        await session.flush()
        for x in projects.classes_in_project:
            list_out.append(ClassesOutSchema(id=x.id, name=x.name, red=x.red, green=x.green, blue=x.blue))
        await session.commit()
        return list_out
    except IntegrityError:
        await session.rollback()
        raise


@connection
async def get_classes(session, project: ProjectOutSchema) -> list[ClassesOutSchema]:
    project_db = await session.scalar(select(Project)
                                   .filter(Project.id == project.id)
                                   .options(selectinload(Project.classes_in_project)))
    list_out = []
    for x in project_db.classes_in_project:
        list_out.append(ClassesOutSchema(id=x.id, name=x.name, red=x.red, green=x.green, blue=x.blue))
    return list_out


@connection
async def delete_class_by_id(session, project: ProjectOutSchema, class_id: int) -> bool:
    project_db = await session.scalar(select(Project)
                                   .filter(Project.id == project.id)
                                   .options(selectinload(Project.classes_in_project)))
    for x in project_db.classes_in_project:
        if x.id == class_id:
            await session.delete(x)
            await session.commit()
            return True
    return False
