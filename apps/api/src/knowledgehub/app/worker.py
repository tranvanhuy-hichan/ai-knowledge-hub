"""Run with: python -m knowledgehub.app.worker"""

import asyncio
import logging
import time

from knowledgehub.app.container import build_container
from knowledgehub.app.settings import Settings

_IDLE_SECONDS = 2
_PURGE_EVERY_SECONDS = 3600
log = logging.getLogger("knowledgehub.worker")


async def run() -> None:
    container = build_container(Settings())
    last_purge = 0.0
    log.info("worker started")
    while True:
        try:
            if time.monotonic() - last_purge > _PURGE_EVERY_SECONDS:
                await container.ingestion.purge_deleted()
                last_purge = time.monotonic()
            # documents become searchable first; the wiki is made when none is waiting
            busy = await container.ingestion.run_next() or await container.wiki_builder.run_next()
        except Exception:
            log.exception("worker step failed")
            busy = False
        if not busy:
            await asyncio.sleep(_IDLE_SECONDS)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        asyncio.run(run())
    except KeyboardInterrupt:  # Ctrl+C, or a restart after a change of code
        log.info("worker stopped")
