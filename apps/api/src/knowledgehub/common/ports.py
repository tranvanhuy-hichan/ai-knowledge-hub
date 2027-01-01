"""What the services need from the outside world."""

from collections.abc import AsyncIterator
from typing import Protocol


class ObjectStore(Protocol):
    async def put(self, key: str, data: bytes) -> None: ...
    async def get(self, key: str) -> bytes: ...
    async def remove(self, key: str) -> None: ...


class Embedder(Protocol):
    model: str

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """For passages that will be searched."""
        ...

    async def embed_query(self, text: str) -> list[float]:
        """For what a person asks; some models want it worded differently from a passage."""
        ...


class Reranker(Protocol):
    async def rerank(self, query: str, passages: list[str]) -> list[float]: ...


class ChatModel(Protocol):
    model: str

    def stream(self, messages: list[dict]) -> AsyncIterator[str]: ...


class EmailSender(Protocol):
    async def send(self, to: str, subject: str, body: str) -> None: ...


class TextExtractor(Protocol):
    async def extract(self, data: bytes, extension: str) -> list[str]:
        """The text of each page."""
        ...

    async def to_pdf(self, data: bytes, extension: str) -> bytes: ...


class WordWriter(Protocol):
    async def write(self, content: str) -> bytes: ...


class IdentityVerifier(Protocol):
    async def verify(self, credential: str) -> tuple[str, str, str]:
        """(subject, email, full name)"""
        ...
