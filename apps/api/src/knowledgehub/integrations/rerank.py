"""A llama.cpp server running a reranking model (`llama-server --rerank`)."""

import httpx

from knowledgehub.common.errors import ModelUnavailable


class HttpReranker:
    def __init__(self, base_url: str, timeout: float = 60) -> None:
        self._client = httpx.AsyncClient(base_url=base_url.rstrip("/"), timeout=timeout)

    async def rerank(self, query: str, passages: list[str]) -> list[float]:
        """One score between 0 and 1 per passage, in the order given."""
        try:
            response = await self._client.post("/v1/rerank", json={"query": query, "documents": passages})
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise ModelUnavailable("Mô hình xếp hạng chưa chạy") from error
        scores = [0.0] * len(passages)
        for item in response.json()["results"]:
            scores[item["index"]] = item["relevance_score"]
        return scores
