import asyncio

from google.auth.transport.requests import Request
from google.oauth2 import id_token

from knowledgehub.common.errors import Unauthorized


class GoogleIdentityVerifier:
    def __init__(self, client_id: str) -> None:
        self._client_id = client_id

    async def verify(self, credential: str) -> tuple[str, str, str]:
        try:
            claims = await asyncio.to_thread(id_token.verify_oauth2_token, credential, Request(), self._client_id)
        except ValueError as error:
            raise Unauthorized("Đăng nhập Google không hợp lệ") from error
        if not claims.get("email_verified"):
            raise Unauthorized("Email Google chưa được xác minh")
        return claims["sub"], claims["email"].lower(), claims.get("name", "")
