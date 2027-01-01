from sqlalchemy import delete, select, update

from knowledgehub.modules.auth.models.user import LoginCode, User


class UserRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def get(self, user_id) -> User | None:
        async with self._session() as session:
            return await session.get(User, user_id)

    async def find_by_email(self, email: str) -> User | None:
        async with self._session() as session:
            return await session.scalar(select(User).where(User.email == email))

    async def insert(self, email: str, full_name: str, google_sub: str | None) -> User:
        user = User(email=email, full_name=full_name, google_sub=google_sub)
        async with self._session.begin() as session:
            session.add(user)
        return user

    async def set_password(self, user_id, password_hash: str, full_name: str | None = None) -> None:
        values = {"password_hash": password_hash}
        if full_name is not None:
            values["full_name"] = full_name
        async with self._session.begin() as session:
            await session.execute(update(User).where(User.id == user_id).values(**values))

    async def save_code(self, email: str, code_hash: str, expires_at) -> None:
        async with self._session.begin() as session:
            await session.merge(LoginCode(email=email, code_hash=code_hash, expires_at=expires_at, attempts=0))

    async def count_attempt(self, email: str) -> LoginCode | None:
        statement = (
            update(LoginCode).where(LoginCode.email == email)
            .values(attempts=LoginCode.attempts + 1).returning(LoginCode)
        )
        async with self._session.begin() as session:
            return await session.scalar(statement)

    async def remove_code(self, email: str) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(LoginCode).where(LoginCode.email == email))
