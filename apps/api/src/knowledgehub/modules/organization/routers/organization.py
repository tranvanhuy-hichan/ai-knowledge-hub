import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.auth.schemas.auth import OrgOut
from knowledgehub.modules.organization.schemas import organization as schemas

router = APIRouter(prefix="/api/orgs", tags=["organizations"])


@router.post("", status_code=201, response_model=OrgOut)
async def set_up(user: CurrentUser, app: AppContainer):
    organization = await app.organizations.set_up(user.id)
    return {"id": organization.id, "name": organization.name, "role": "owner"}


@router.get("/{org_id}/members", response_model=PageOut[schemas.MemberOut])
async def list_members(org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging):
    return await app.organizations.list_members(org_id, user.id, paging)


@router.post("/{org_id}/members", status_code=201, response_model=schemas.InviteOut)
async def invite_member(org_id: uuid.UUID, body: schemas.InviteIn, user: CurrentUser, app: AppContainer):
    return {"status": await app.organizations.invite(org_id, user.id, body.email, body.role)}


@router.patch("/{org_id}/members/{user_id}", status_code=204)
async def change_role(
    org_id: uuid.UUID, user_id: uuid.UUID, body: schemas.RoleIn, user: CurrentUser, app: AppContainer
):
    await app.organizations.change_role(org_id, user.id, user_id, body.role)


@router.delete("/{org_id}/members/{user_id}", status_code=204)
async def remove_member(org_id: uuid.UUID, user_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.organizations.remove_member(org_id, user.id, user_id)


@router.post("/{org_id}/accounts", status_code=201, response_model=schemas.MemberOut)
async def create_account(org_id: uuid.UUID, body: schemas.AccountIn, user: CurrentUser, app: AppContainer):
    return await app.accounts.create(org_id, user.id, body.email, body.full_name, body.password, body.role)


@router.put("/{org_id}/members/{user_id}/password", status_code=204)
async def reset_password(
    org_id: uuid.UUID, user_id: uuid.UUID, body: schemas.PasswordIn, user: CurrentUser, app: AppContainer
):
    await app.accounts.reset_password(org_id, user.id, user_id, body.password)


@router.get("/{org_id}/members/{user_id}/knowledge-bases", response_model=list[schemas.GrantOut])
async def list_grants(org_id: uuid.UUID, user_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.accounts.grants(org_id, user.id, user_id)


@router.put("/{org_id}/members/{user_id}/knowledge-bases", response_model=list[schemas.GrantOut])
async def set_grants(
    org_id: uuid.UUID, user_id: uuid.UUID, body: schemas.GrantsIn, user: CurrentUser, app: AppContainer
):
    grants = [(item.kb_id, item.role) for item in body.grants]
    return await app.accounts.set_grants(org_id, user.id, user_id, grants)
