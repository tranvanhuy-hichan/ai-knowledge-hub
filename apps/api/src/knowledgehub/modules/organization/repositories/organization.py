from sqlalchemy import delete, func, select, update

from knowledgehub.common.database import utc_now
from knowledgehub.modules.auth.models.user import User
from knowledgehub.modules.knowledge_base.models.knowledge_base import KbMember, KnowledgeBase
from knowledgehub.modules.organization.models.organization import Invitation, Organization, OrgMember


class OrganizationRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def exists(self) -> bool:
        async with self._session() as session:
            return await session.scalar(select(Organization.id).limit(1)) is not None

    async def insert_with_owner(self, name: str, owner_id) -> Organization:
        organization = Organization(name=name)
        async with self._session.begin() as session:
            session.add(organization)
            await session.flush()
            session.add(OrgMember(org_id=organization.id, user_id=owner_id, role="owner"))
        return organization

    async def list_for_user(self, user_id) -> list:
        statement = (
            select(Organization.id, Organization.name, OrgMember.role)
            .join(OrgMember, OrgMember.org_id == Organization.id)
            .where(OrgMember.user_id == user_id)
            .order_by(Organization.name)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def role_of(self, org_id, user_id) -> str | None:
        statement = select(OrgMember.role).where(OrgMember.org_id == org_id, OrgMember.user_id == user_id)
        async with self._session() as session:
            return await session.scalar(statement)

    async def member_page(self, org_id, limit: int, offset: int) -> tuple[list, int]:
        statement = (
            select(User.id.label("user_id"), User.email, User.full_name, OrgMember.role)
            .join(OrgMember, OrgMember.user_id == User.id)
            .where(OrgMember.org_id == org_id)
            .order_by(User.full_name, User.id)
            .limit(limit).offset(offset)
        )
        count = select(func.count()).select_from(OrgMember).where(OrgMember.org_id == org_id)
        async with self._session() as session:
            rows = list((await session.execute(statement)).all())
            return rows, await session.scalar(count)

    async def count_owners(self, org_id) -> int:
        statement = select(func.count()).select_from(OrgMember).where(
            OrgMember.org_id == org_id, OrgMember.role == "owner"
        )
        async with self._session() as session:
            return await session.scalar(statement)

    async def save_member(self, org_id, user_id, role: str) -> None:
        async with self._session.begin() as session:
            await session.merge(OrgMember(org_id=org_id, user_id=user_id, role=role))

    async def remove_member(self, org_id, user_id) -> None:
        kb_ids = select(KnowledgeBase.id).where(KnowledgeBase.org_id == org_id)
        async with self._session.begin() as session:
            await session.execute(delete(KbMember).where(KbMember.user_id == user_id, KbMember.kb_id.in_(kb_ids)))
            await session.execute(delete(OrgMember).where(OrgMember.org_id == org_id, OrgMember.user_id == user_id))

    async def add_invitation(self, org_id, email: str, role: str, invited_by) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(Invitation).where(
                Invitation.org_id == org_id, Invitation.email == email, Invitation.accepted_at.is_(None)
            ))
            session.add(Invitation(org_id=org_id, email=email, role=role, invited_by=invited_by))

    async def accept_invitations(self, user_id, email: str) -> None:
        pending = (Invitation.email == email, Invitation.accepted_at.is_(None))
        async with self._session.begin() as session:
            for invitation in await session.scalars(select(Invitation).where(*pending)):
                await session.merge(OrgMember(org_id=invitation.org_id, user_id=user_id, role=invitation.role))
            await session.execute(update(Invitation).where(*pending).values(accepted_at=utc_now()))
