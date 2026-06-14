from datetime import datetime, timedelta
from typing import Any, cast

import bcrypt
from jose import jwt

from config import config


def hash_password(password: str) -> bytes:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())


def compare_hash(password: str, hash_pass: bytes) -> bool:
    return bcrypt.checkpw(password.encode(), hash_pass)


def encode_jwt(
    payload: dict[str, Any],
    key: str = config.auth_jwt.private_key.read_text()
) -> str:
    payload["exp"] = datetime.utcnow() + timedelta(minutes=30)
    payload["iat"] = datetime.utcnow()
    return cast(str, jwt.encode(payload, key, algorithm="RS256"))


def decode_jwt(
    token: str,
    key: str = config.auth_jwt.public_key.read_text()
) -> dict[str, Any]:
    return cast(dict[str, Any], jwt.decode(token, key, algorithms=["RS256"]))
