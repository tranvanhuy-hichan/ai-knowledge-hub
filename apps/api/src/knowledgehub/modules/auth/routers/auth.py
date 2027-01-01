from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser
from knowledgehub.app.security import create_token
from knowledgehub.modules.auth.schemas import auth as schemas

router = APIRouter(prefix="/api", tags=["auth"])


def _session(app, user) -> dict:
    token = create_token(user.id, app.settings.jwt_secret, app.settings.jwt_ttl_hours)
    return {"token": token, "user": user}


@router.get("/config", response_model=schemas.ConfigOut)
async def get_config(app: AppContainer):
    return {
        "google_client_id": app.settings.google_client_id,
        "max_upload_mb": app.settings.max_upload_mb,
        "llm_model": app.settings.llm_model,
    }


@router.post("/auth/email-code", response_model=schemas.CodeOut)
async def request_code(body: schemas.EmailCodeIn, app: AppContainer):
    return {"dev_code": await app.auth.request_code(body.email)}


@router.post("/auth/email-code/verify", response_model=schemas.SessionOut)
async def verify_code(body: schemas.VerifyCodeIn, app: AppContainer):
    user = await app.auth.verify_code(body.email, body.code, body.full_name)
    return _session(app, user)


@router.post("/auth/password", response_model=schemas.SessionOut)
async def sign_in_with_password(body: schemas.PasswordLoginIn, app: AppContainer):
    user = await app.auth.sign_in_with_password(body.email, body.password)
    return _session(app, user)


@router.put("/me/password", status_code=204)
async def change_password(body: schemas.ChangePasswordIn, user: CurrentUser, app: AppContainer):
    await app.auth.change_password(user, body.current, body.new)


@router.post("/auth/google", response_model=schemas.SessionOut)
async def sign_in_with_google(body: schemas.GoogleIn, app: AppContainer):
    user = await app.auth.sign_in_with_google(body.credential)
    return _session(app, user)


@router.get("/me", response_model=schemas.MeOut)
async def get_me(user: CurrentUser, app: AppContainer):
    return {"user": user, "organizations": await app.organizations.list_for_user(user.id)}
