from pydantic import BaseModel


class UserAuthSchema(BaseModel):
    username: str


class UserSchema(UserAuthSchema):
    id: int
    hash_pass: str


class UserSetSchema(BaseModel):
    username: str
    password_hash: str