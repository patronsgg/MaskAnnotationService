import functools
from typing import  TypeVar, Callable, Awaitable
from typing_extensions import Concatenate, ParamSpec
from sqlalchemy.ext.asyncio import AsyncSession


from app.db.database import async_session, engine, Base
from app.db.models import (
    Annotation,
    Class,
    DataSource,
    Frame,
    Image,
    Project,
    Task,
    TypeAnnotation,
    User,
    projects_classes_table,
)
import logging

logger = logging.getLogger(__name__)

P = ParamSpec("P")
R = TypeVar("R")


def connection(
    func: Callable[Concatenate[AsyncSession, P], Awaitable[R]],
) -> Callable[P, Awaitable[R]]:
    @functools.wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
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


async def create_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
