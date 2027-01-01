from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from knowledgehub.app.container import Container, build_container
from knowledgehub.app.settings import Settings
from knowledgehub.common.errors import DomainError
from knowledgehub.modules.assistant.routers import assistant
from knowledgehub.modules.auth.routers import auth
from knowledgehub.modules.chat.routers import chat
from knowledgehub.modules.dashboard.routers import dashboard
from knowledgehub.modules.document.routers import document
from knowledgehub.modules.drafting.routers import draft
from knowledgehub.modules.knowledge_base.routers import knowledge_base
from knowledgehub.modules.note.routers import note
from knowledgehub.modules.notification.routers import notification
from knowledgehub.modules.organization.routers import organization
from knowledgehub.modules.reading.routers import reading
from knowledgehub.modules.search.routers import search
from knowledgehub.modules.task.routers import task
from knowledgehub.modules.wiki.routers import wiki

_ROUTERS = (
    auth, organization, knowledge_base, document, search, chat, dashboard, note, task, assistant, draft, notification,
    wiki, reading,
)


def create_app(container: Container | None = None) -> FastAPI:
    if container is None:
        container = build_container(Settings())

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        await container.database.dispose()

    app = FastAPI(title="Knowledge Hub API", lifespan=lifespan)
    app.state.container = container
    app.add_middleware(
        CORSMiddleware, allow_origins=container.settings.cors_origins, allow_methods=["*"], allow_headers=["*"]
    )
    _add_error_handlers(app)
    for module in _ROUTERS:
        app.include_router(module.router)

    @app.get("/api/health")
    async def health() -> dict:
        return {"ok": True}

    return app


def _add_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def domain_error(_: Request, error: DomainError) -> JSONResponse:
        return JSONResponse({"detail": str(error)}, status_code=error.status_code)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, error: RequestValidationError) -> JSONResponse:
        first = error.errors()[0]
        field = ".".join(str(part) for part in first["loc"][1:])
        return JSONResponse({"detail": f"Dữ liệu không hợp lệ: {field}"}, status_code=400)

    @app.exception_handler(IntegrityError)
    async def duplicate(_: Request, error: IntegrityError) -> JSONResponse:
        return JSONResponse({"detail": "Dữ liệu bị trùng hoặc không còn tồn tại"}, status_code=409)
