from knowledgehub.common.errors import Invalid, NotFound, PermissionDenied
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.common.ports import EmailSender
from knowledgehub.modules.audit.repositories.audit import AuditRepository
from knowledgehub.modules.auth.repositories.user import UserRepository
from knowledgehub.modules.organization.models.organization import ADMIN_ROLES, ORG_ROLES
from knowledgehub.modules.organization.repositories.organization import OrganizationRepository


class OrganizationService:
    def __init__(
        self,
        repository: OrganizationRepository,
        users: UserRepository,
        audit: AuditRepository,
        mailer: EmailSender,
        app_url: str,
    ) -> None:
        self._repository = repository
        self._users = users
        self._audit = audit
        self._mailer = mailer
        self._app_url = app_url

    async def require_member(self, org_id, user_id) -> str:
        role = await self._repository.role_of(org_id, user_id)
        if role is None:
            raise NotFound("Không tìm thấy tổ chức")
        return role

    async def require_admin(self, org_id, user_id) -> str:
        role = await self.require_member(org_id, user_id)
        if role not in ADMIN_ROLES:
            raise PermissionDenied("Chỉ quản trị tổ chức làm được việc này")
        return role

    async def list_for_user(self, user_id) -> list:
        return await self._repository.list_for_user(user_id)

    async def set_up(self, user_id):
        """This installation serves one organisation: whoever signs in first owns it."""
        if await self._repository.exists():
            raise PermissionDenied("Tài khoản của bạn chưa được mời vào Knowledge Hub")
        return await self._repository.insert_with_owner("Knowledge Hub", user_id)

    async def list_members(self, org_id, user_id, pagination: Pagination) -> Page:
        await self.require_member(org_id, user_id)
        rows, total = await self._repository.member_page(org_id, pagination.page_size, pagination.offset)
        return make_page(rows, total, pagination)

    async def invite(self, org_id, actor_id, email: str, role: str) -> str:
        actor_role = await self.require_admin(org_id, actor_id)
        _check_role_change(actor_role, role)
        email = email.strip().lower()
        user = await self._users.find_by_email(email)
        if user is None:
            await self._repository.add_invitation(org_id, email, role, actor_id)
            status = "invited"
        else:
            if await self._repository.role_of(org_id, user.id) is not None:
                raise Invalid("Người này đã là thành viên")
            await self._repository.save_member(org_id, user.id, role)
            status = "added"
        await self._mailer.send(email, "Lời mời vào Knowledge Hub", f"Đăng nhập tại {self._app_url}")
        await self._audit.add(org_id, actor_id, "member.invited", target_name=email)
        return status

    async def change_role(self, org_id, actor_id, user_id, role: str) -> None:
        actor_role = await self.require_admin(org_id, actor_id)
        current = await self.require_member(org_id, user_id)
        _check_role_change(actor_role, role)
        _check_role_change(actor_role, current)
        if current == "owner" and role != "owner":
            await self._require_another_owner(org_id)
        await self._repository.save_member(org_id, user_id, role)
        await self._audit.add(org_id, actor_id, "member.role_changed")

    async def remove_member(self, org_id, actor_id, user_id) -> None:
        actor_role = await self.require_admin(org_id, actor_id)
        current = await self.require_member(org_id, user_id)
        _check_role_change(actor_role, current)
        if current == "owner":
            await self._require_another_owner(org_id)
        await self._repository.remove_member(org_id, user_id)
        await self._audit.add(org_id, actor_id, "member.removed")

    async def accept_invitations(self, user_id, email: str) -> None:
        await self._repository.accept_invitations(user_id, email)

    async def _require_another_owner(self, org_id) -> None:
        if await self._repository.count_owners(org_id) <= 1:
            raise Invalid("Tổ chức phải còn ít nhất một chủ sở hữu")


def _check_role_change(actor_role: str, role: str) -> None:
    if role not in ORG_ROLES:
        raise Invalid("Vai trò không hợp lệ")
    if role == "owner" and actor_role != "owner":
        raise PermissionDenied("Chỉ chủ sở hữu làm được việc này")
