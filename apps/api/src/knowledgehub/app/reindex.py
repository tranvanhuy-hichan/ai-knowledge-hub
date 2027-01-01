"""Run with: python -m knowledgehub.app.reindex"""

import asyncio

from knowledgehub.app.container import build_container
from knowledgehub.app.settings import Settings


async def run() -> None:
    container = build_container(Settings())
    count = await container.reindex.run()
    print(f"re-embedded {count} passages")


if __name__ == "__main__":
    asyncio.run(run())
