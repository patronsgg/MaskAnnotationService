from fastapi import APIRouter, Depends, Form, HTTPException
from pydantic import BaseModel
from starlette import status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.dao.users import get_user, set_user
from app.schemas.user import UserSchema, UserAuthSchema, UserSetSchema, UserAuthJWTSchema
from app.utils.auth import encode_jwt, compare_hash, hash_password, decode_jwt

router = APIRouter(prefix="/auth", tags=["Auth"])
http_bearer = HTTPBearer()

class TokenInfo(BaseModel):
    access_token: str
    token_type: str

async def validate_auth_user(
    username: str = Form(),
    password: str = Form(),
) -> UserSchema:
    unauthed_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="invalid username or password",
    )

    if not (user := await get_user(UserAuthSchema(username=username))):
        raise unauthed_exc
    if compare_hash(password, user.hash_pass.encode()):
        return user
    raise unauthed_exc


async def get_current_auth_user(
    cred: HTTPAuthorizationCredentials = Depends(http_bearer),
) -> UserSchema:
    token = cred.credentials
    payload = decode_jwt(token)
    auth_user_jwt = UserAuthSchema(username=payload["username"])
    user = await get_user(auth_user_jwt)
    if user:
        return user
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="invalid data"
    )


@router.post("/login", response_model=TokenInfo)
def auth_user(
    user: UserSchema = Depends(validate_auth_user),
) -> TokenInfo:
    jwt_payload = {
        "sub": str(user.id),
        "username": user.username,
    }
    token = encode_jwt(jwt_payload)
    return TokenInfo(
        access_token=token,
        token_type="Bearer",
    )


@router.post("/register")
async def register_user(
    user: UserSetSchema,
) -> str:
    user.password_hash = hash_password(user.password_hash).decode()
    result = await set_user(user)
    if result:
        return "Success"
    else:
        return "Error"