import asyncio

from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine

from knowledgehub.app import database  # noqa: F401  registers every table
from knowledgehub.app.settings import Settings
from knowledgehub.common.database import Base


def _run(connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


async def _main() -> None:
    engine = create_async_engine(Settings().database_url)
    async with engine.connect() as connection:
        await connection.run_sync(_run)
    await engine.dispose()


asyncio.run(_main())
