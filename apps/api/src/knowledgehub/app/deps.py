from typing import Annotated

from fastapi import Depends, Query, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from knowledgehub.app.container import Container
from knowledgehub.app.security import read_token
from knowledgehub.common.errors import Unauthorized
from knowledgehub.common.pagination import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE, Pagination
from knowledgehub.modules.auth.models.user import User

_bearer = HTTPBearer(auto_error=False)


def get_container(request: Request) -> Container:
    return request.app.state.container


async def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    container: Container = Depends(get_container),
) -> User:
    if credentials is None:
        raise Unauthorized("Chưa đăng nhập")
    user_id = read_token(credentials.credentials, container.settings.jwt_secret)
    user = await container.users.get(user_id)
    if user is None:
        raise Unauthorized("Tài khoản không tồn tại")
    return user


def parse_pagination(
    page: int = 1, page_size: int = Query(DEFAULT_PAGE_SIZE, alias="pageSize")
) -> Pagination:
    page = max(1, min(page, 1_000_000))
    if page_size < 1:
        page_size = DEFAULT_PAGE_SIZE
    return Pagination(page, min(page_size, MAX_PAGE_SIZE))


CurrentUser = Annotated[User, Depends(current_user)]
AppContainer = Annotated[Container, Depends(get_container)]
Paging = Annotated[Pagination, Depends(parse_pagination)]
