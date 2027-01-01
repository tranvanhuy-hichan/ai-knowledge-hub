import uuid
from datetime import timedelta

import jwt

from knowledgehub.common.database import utc_now
from knowledgehub.common.errors import Unauthorized

_ALGORITHM = "HS256"


def create_token(user_id: uuid.UUID, secret: str, ttl_hours: int) -> str:
    payload = {"sub": str(user_id), "exp": utc_now() + timedelta(hours=ttl_hours)}
    return jwt.encode(payload, secret, algorithm=_ALGORITHM)


def read_token(token: str, secret: str) -> uuid.UUID:
    try:
        payload = jwt.decode(token, secret, algorithms=[_ALGORITHM], options={"require": ["sub", "exp"]})
        return uuid.UUID(payload["sub"])
    except (jwt.PyJWTError, ValueError) as error:
        raise Unauthorized("Phiên đăng nhập không hợp lệ hoặc đã hết hạn") from error
