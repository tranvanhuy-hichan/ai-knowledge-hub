"""Vectors of two models cannot be compared: after a change of embedding model, make them again."""

from knowledgehub.common.ports import Embedder
from knowledgehub.modules.ingestion.repositories.chunk import ChunkRepository

_BATCH = 64


class ReindexService:
    def __init__(self, chunks: ChunkRepository, embedder: Embedder) -> None:
        self._chunks = chunks
        self._embedder = embedder

    async def run(self) -> int:
        """Safe to stop and start again: only passages of another model are taken."""
        done = 0
        while rows := await self._chunks.of_other_model(self._embedder.model, _BATCH):
            vectors = await self._embedder.embed([row.content for row in rows])
            await self._chunks.set_vectors([row.id for row in rows], vectors, self._embedder.model)
            done += len(rows)
        return done
