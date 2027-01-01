"""Accounts made by an administrator, and what each of them may open."""

from knowledgehub.common.errors import Invalid, PermissionDenied
from knowledgehub.common.passwords import hash_password
from knowledgehub.common.text import require_text
from knowledgehub.modules.audit.repositories.audit import AuditRepository
from knowledgehub.modules.auth.repositories.user import UserRepository
from knowledgehub.modules.knowledge_base.models.knowledge_base import KB_ROLES
from knowledgehub.modules.knowledge_base.repositories.knowledge_base import KnowledgeBaseRepository
from knowledgehub.modules.notification.services.notification import NotificationService
from knowledgehub.modules.organization.repositories.organization import OrganizationRepository
from knowledgehub.modules.organization.services.organization import OrganizationService


class AccountService:
    def __init__(
        self,
        organizations: OrganizationService,
        repository: OrganizationRepository,
        users: UserRepository,
        knowledge_bases: KnowledgeBaseRepository,
        audit: AuditRepository,
        notifications: NotificationService,
    ) -> None:
        self._organizations = organizations
        self._repository = repository
        self._users = users
        self._knowledge_bases = knowledge_bases
        self._audit = audit
        self._notifications = notifications

    async def create(self, org_id, actor_id, email: str, full_name: str, password: str, role: str):
        actor_role = await self._organizations.require_admin(org_id, actor_id)
        _check_target(actor_role, role)
        email = email.strip().lower()
        full_name = require_text(full_name, 120, "Họ tên")
        password_hash = hash_password(password)
        user = await self._users.find_by_email(email)
        if user is None:
            user = await self._users.insert(email, full_name, None)
        elif await self._repository.role_of(org_id, user.id) is not None:
            raise Invalid("Email này đã có tài khoản")
        await self._users.set_password(user.id, password_hash, full_name)
        await self._repository.save_member(org_id, user.id, role)
        await self._audit.add(org_id, actor_id, "member.created", target_name=email)
        return {"user_id": user.id, "email": email, "full_name": full_name, "role": role}

    async def reset_password(self, org_id, actor_id, user_id, password: str) -> None:
        actor_role = await self._organizations.require_admin(org_id, actor_id)
        _check_target(actor_role, await self._organizations.require_member(org_id, user_id))
        await self._users.set_password(user_id, hash_password(password))
        await self._audit.add(org_id, actor_id, "member.password_reset")

    async def grants(self, org_id, actor_id, user_id) -> list[dict]:
        await self._organizations.require_admin(org_id, actor_id)
        await self._organizations.require_member(org_id, user_id)
        return await self._knowledge_bases.grants(org_id, user_id)

    async def set_grants(self, org_id, actor_id, user_id, grants: list[tuple]) -> list[dict]:
        """`grants` is (knowledge base id, role); an empty role takes the access away."""
        current = {item["kb_id"]: item for item in await self.grants(org_id, actor_id, user_id)}
        for kb_id, role in grants:
            if kb_id not in current or (role and role not in KB_ROLES):
                raise Invalid("Quyền kho không hợp lệ")
        for kb_id, role in grants:
            kb = current[kb_id]
            if kb["role"] == role:
                continue
            if not role:
                await self._knowledge_bases.remove_member(kb_id, user_id)
                await self._audit.add(org_id, actor_id, "kb.unshared", kb_id, kb["name"])
                continue
            await self._knowledge_bases.save_member(kb_id, user_id, role)
            await self._audit.add(org_id, actor_id, "kb.shared", kb_id, kb["name"])
            title = f"cấp cho bạn quyền dùng kho “{kb['name']}”"
            await self._notifications.send(
                org_id, actor_id, {user_id}, "share", title, f"/knowledge-bases/{kb_id}"
            )
        return await self._knowledge_bases.grants(org_id, user_id)


def _check_target(actor_role: str, role: str) -> None:
    if role not in ("owner", "admin", "member"):
        raise Invalid("Vai trò không hợp lệ")
    if role == "owner" and actor_role != "owner":
        raise PermissionDenied("Chỉ chủ sở hữu làm được việc này")
