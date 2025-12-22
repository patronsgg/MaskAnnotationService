import asyncio

from app.db.database import async_session, engine, Base
from app.db.models import User, Project, Task, Image, Annotation, TypeAnnotation, Class, projects_classes_table
import logging

logger = logging.getLogger(__name__)


def connection(func):
    async def wrapper(*args, **kwargs):
        async with async_session() as session:
            try:
                return await func(session, *args, **kwargs)
            except Exception as e:
                logger.error(f"Error in {func.__name__}: {e}")
                await session.rollback()
                raise
            finally:
                await session.close()
    return wrapper


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
