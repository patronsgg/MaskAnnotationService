from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import connection
from app.db.models import User
from app.schemas.user import UserSchema, UserAuthSchema, UserSetSchema


@connection
async def get_user(session: AsyncSession, user: UserAuthSchema) -> UserSchema | None:
    find_user = await session.scalar(select(User).filter(User.username == user.username))
    if not find_user:
        return None
    user = UserSchema(id=find_user.id, username=find_user.username, hash_pass=find_user.password_hash)
    return user


@connection
async def set_user(session: AsyncSession, user: UserSetSchema) -> UserSchema | bool:
    find_user = await session.scalar(select(User).filter(User.username == user.username))
    if find_user:
        return False
    new_user = User(username=user.username, password_hash=user.password_hash)
    session.add(new_user)
    try:
        await session.flush()  # получаем new_user.id без commit
        new_id = new_user.id  # сохраняем до commit (на случай expire)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return False
    return UserSchema(id=new_id, username=user.username, hash_pass=user.password_hash)
