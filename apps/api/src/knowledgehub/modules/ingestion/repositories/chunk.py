from sqlalchemy import select, update

from knowledgehub.modules.ingestion.models.chunk import Chunk


class ChunkRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def of_other_model(self, model: str, limit: int) -> list:
        statement = select(Chunk.id, Chunk.content).where(Chunk.embedding_model != model).limit(limit)
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def set_vectors(self, ids: list, vectors: list[list[float]], model: str) -> None:
        async with self._session.begin() as session:
            for chunk_id, vector in zip(ids, vectors, strict=True):
                await session.execute(
                    update(Chunk).where(Chunk.id == chunk_id).values(embedding=vector, embedding_model=model)
                )
