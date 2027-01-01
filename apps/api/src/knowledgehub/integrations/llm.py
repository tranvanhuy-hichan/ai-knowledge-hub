"""Any server that speaks the OpenAI API: Ollama, Gemini, ..."""

import json
from collections.abc import AsyncIterator

import httpx

from knowledgehub.common.errors import ModelUnavailable

_BUSY = "Mô hình AI đang bận hoặc chưa chạy, hãy thử lại sau"
_BATCH = 16


def _client(base_url: str, api_key: str) -> httpx.AsyncClient:
    headers = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return httpx.AsyncClient(base_url=base_url.rstrip("/"), headers=headers, timeout=300)


class OpenAIEmbedder:
    def __init__(self, base_url: str, model: str, api_key: str = "", query_instruction: str = "") -> None:
        self.model = model
        self._query_instruction = query_instruction
        self._client = _client(base_url, api_key)

    async def embed_query(self, text: str) -> list[float]:
        if self._query_instruction:
            text = f"Instruct: {self._query_instruction}\nQuery:{text}"
        return (await self.embed([text]))[0]

    async def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for start in range(0, len(texts), _BATCH):
            batch = texts[start : start + _BATCH]
            try:
                response = await self._client.post("/embeddings", json={"model": self.model, "input": batch})
                response.raise_for_status()
            except httpx.HTTPError as error:
                raise ModelUnavailable(_BUSY) from error
            items = sorted(response.json()["data"], key=lambda item: item["index"])
            vectors.extend(item["embedding"] for item in items)
        return vectors


class OpenAIChatModel:
    def __init__(self, base_url: str, model: str, api_key: str = "", reasoning_effort: str = "") -> None:
        self.model = model
        self._reasoning_effort = reasoning_effort
        self._client = _client(base_url, api_key)

    async def stream(self, messages: list[dict]) -> AsyncIterator[str]:
        body = {"model": self.model, "messages": messages, "stream": True, "temperature": 0.1}
        if self._reasoning_effort:
            body["reasoning_effort"] = self._reasoning_effort
        try:
            async with self._client.stream("POST", "/chat/completions", json=body) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    token = _read_token(line)
                    if token:
                        yield token
        except httpx.HTTPError as error:
            raise ModelUnavailable(_BUSY) from error


def _read_token(line: str) -> str:
    if not line.startswith("data: ") or line == "data: [DONE]":
        return ""
    choices = json.loads(line[6:]).get("choices") or []
    if not choices:
        return ""
    return choices[0].get("delta", {}).get("content") or ""
