import hashlib
import hmac
import secrets
from datetime import timedelta

from knowledgehub.common.database import utc_now
from knowledgehub.common.errors import Invalid, Unauthorized
from knowledgehub.common.passwords import check_password, hash_password
from knowledgehub.common.ports import EmailSender, IdentityVerifier
from knowledgehub.common.rate_limit import RateLimiter
from knowledgehub.modules.auth.models.user import User
from knowledgehub.modules.auth.repositories.user import UserRepository
from knowledgehub.modules.organization.services.organization import OrganizationService

_CODE_MINUTES = 10
_MAX_ATTEMPTS = 5


class AuthService:
    def __init__(
        self,
        users: UserRepository,
        organizations: OrganizationService,
        mailer: EmailSender,
        identity: IdentityVerifier | None,
        secret: str,
        shows_dev_code: bool,
    ) -> None:
        self._users = users
        self._organizations = organizations
        self._mailer = mailer
        self._identity = identity
        self._secret = secret.encode()
        self._shows_dev_code = shows_dev_code
        self._limiter = RateLimiter(limit=5, window_seconds=600)
        self._password_limiter = RateLimiter(limit=10, window_seconds=600)

    async def request_code(self, email: str) -> str | None:
        """Returns the code only when email is not really sent (development)."""
        email = email.strip().lower()
        self._limiter.check(email)
        code = f"{secrets.randbelow(1_000_000):06d}"
        expires_at = utc_now() + timedelta(minutes=_CODE_MINUTES)
        await self._users.save_code(email, self._hash(code), expires_at)
        await self._mailer.send(email, "Mã đăng nhập Knowledge Hub", f"Mã của bạn: {code}")
        user = await self._users.find_by_email(email)
        # an account with a password is never opened by a code shown on screen
        if self._shows_dev_code and (user is None or user.password_hash is None):
            return code
        return None

    async def verify_code(self, email: str, code: str, full_name: str) -> User:
        email = email.strip().lower()
        stored = await self._users.count_attempt(email)
        if stored is None or stored.expires_at < utc_now() or stored.attempts > _MAX_ATTEMPTS:
            raise Unauthorized("Mã đã hết hạn, hãy lấy mã mới")
        if not hmac.compare_digest(stored.code_hash, self._hash(code.strip())):
            raise Unauthorized("Mã không đúng")
        await self._users.remove_code(email)
        return await self._sign_in(email, full_name, None)

    async def sign_in_with_password(self, email: str, password: str) -> User:
        email = email.strip().lower()
        self._password_limiter.check(email)
        user = await self._users.find_by_email(email)
        if user is None or user.password_hash is None or not check_password(password, user.password_hash):
            raise Unauthorized("Email hoặc mật khẩu không đúng")
        return user

    async def change_password(self, user: User, current: str, new: str) -> None:
        self._password_limiter.check(user.email)
        if user.password_hash is not None and not check_password(current, user.password_hash):
            raise Invalid("Mật khẩu hiện tại không đúng")
        await self._users.set_password(user.id, hash_password(new))

    async def sign_in_with_google(self, credential: str) -> User:
        if self._identity is None:
            raise Invalid("Chưa bật đăng nhập Google")
        subject, email, full_name = await self._identity.verify(credential)
        return await self._sign_in(email, full_name, subject)

    async def _sign_in(self, email: str, full_name: str, google_sub: str | None) -> User:
        user = await self._users.find_by_email(email)
        if user is None:
            name = full_name.strip()[:120] or email.split("@")[0]
            user = await self._users.insert(email, name, google_sub)
        await self._organizations.accept_invitations(user.id, email)
        return user

    def _hash(self, code: str) -> str:
        return hmac.new(self._secret, code.encode(), hashlib.sha256).hexdigest()
