import uuid

from fastapi import APIRouter

from knowledgehub.app.deps import AppContainer, CurrentUser, Paging
from knowledgehub.common.schema import PageOut
from knowledgehub.modules.knowledge_base.schemas.knowledge_base import KnowledgeBaseIn, KnowledgeBaseOut
from knowledgehub.modules.organization.schemas.organization import MemberOut, RoleIn

router = APIRouter(prefix="/api", tags=["knowledge-bases"])


@router.get("/orgs/{org_id}/knowledge-bases", response_model=PageOut[KnowledgeBaseOut])
async def list_knowledge_bases(
    org_id: uuid.UUID, user: CurrentUser, app: AppContainer, paging: Paging,
    keyword: str = "", shared: bool = False,
):
    return await app.knowledge_bases.list_page(org_id, user.id, keyword.strip(), shared, paging)


@router.post("/orgs/{org_id}/knowledge-bases", status_code=201, response_model=KnowledgeBaseOut)
async def create_knowledge_base(org_id: uuid.UUID, body: KnowledgeBaseIn, user: CurrentUser, app: AppContainer):
    return await app.knowledge_bases.create(
        org_id, user.id, body.name, body.description, body.color, body.visibility
    )


@router.get("/knowledge-bases/{kb_id}", response_model=KnowledgeBaseOut)
async def get_knowledge_base(kb_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.knowledge_bases.get(kb_id, user.id)


@router.patch("/knowledge-bases/{kb_id}", response_model=KnowledgeBaseOut)
async def update_knowledge_base(kb_id: uuid.UUID, body: KnowledgeBaseIn, user: CurrentUser, app: AppContainer):
    return await app.knowledge_bases.update(
        kb_id, user.id, body.name, body.description, body.color, body.visibility
    )


@router.delete("/knowledge-bases/{kb_id}", status_code=204)
async def delete_knowledge_base(kb_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.knowledge_bases.delete(kb_id, user.id)


@router.get("/knowledge-bases/{kb_id}/members", response_model=list[MemberOut])
async def list_kb_members(kb_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    return await app.knowledge_bases.list_members(kb_id, user.id)


@router.put("/knowledge-bases/{kb_id}/members/{user_id}", status_code=204)
async def share(kb_id: uuid.UUID, user_id: uuid.UUID, body: RoleIn, user: CurrentUser, app: AppContainer):
    await app.knowledge_bases.share(kb_id, user.id, user_id, body.role)


@router.delete("/knowledge-bases/{kb_id}/members/{user_id}", status_code=204)
async def unshare(kb_id: uuid.UUID, user_id: uuid.UUID, user: CurrentUser, app: AppContainer):
    await app.knowledge_bases.unshare(kb_id, user.id, user_id)
