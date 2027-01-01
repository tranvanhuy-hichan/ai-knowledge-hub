import asyncio
import zlib

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from knowledgehub.app.container import build_container
from knowledgehub.app.main import create_app
from knowledgehub.app.settings import Settings
from knowledgehub.common.database import Base
from knowledgehub.common.text import words


class FakeEmbedder:
    """Bag of words: texts that share words are close, which is all the tests need."""

    model = "fake"

    async def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for item in texts:
            vector = [0.0] * 1024
            for word in words(item):
                vector[zlib.crc32(word.encode()) % 1024] += 1.0
            vector[0] += 0.001
            vectors.append(vector)
        return vectors

    async def embed_query(self, text: str) -> list[float]:
        return (await self.embed([text]))[0]


class FakeModel:
    model = "fake"

    def __init__(self) -> None:
        self.calls: list[list[dict]] = []

    async def stream(self, messages: list[dict]):
        self.calls.append(messages)
        for token in ["Theo tài liệu ", "[1]", " và [9]."]:
            yield token


def _test_url() -> str:
    url = Settings().database_url
    return url.rsplit("/", 1)[0] + "/knowledgehub_test"


async def _reset(url: str) -> None:
    engine = create_async_engine(url)
    async with engine.begin() as connection:
        await connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
    await engine.dispose()


class Api:
    def __init__(self, client: TestClient, container) -> None:
        self.client = client
        self.container = container

    def sign_in(self, email: str) -> dict:
        code = self.client.post("/api/auth/email-code", json={"email": email}).json()["devCode"]
        body = {"email": email, "code": code, "fullName": email.split("@")[0]}
        session = self.client.post("/api/auth/email-code/verify", json=body).json()
        return {"Authorization": f"Bearer {session['token']}"}

    def run_worker(self) -> None:
        while self.client.portal.call(self.container.ingestion.run_next):
            pass


@pytest.fixture
def api(tmp_path):
    url = _test_url()
    asyncio.run(_reset(url))
    settings = Settings(
        database_url=url, data_dir=tmp_path, email_adapter="console", storage_adapter="local",
        google_client_id="", max_upload_mb=1, rerank_url="",
    )
    container = build_container(settings, embedder=FakeEmbedder(), model=FakeModel())
    with TestClient(create_app(container)) as client:
        yield Api(client, container)


@pytest.fixture
def office(api):
    """An organisation with its owner, one plain member and a private knowledge base of the owner."""
    owner = api.sign_in("owner@example.com")
    member = api.sign_in("member@example.com")
    org = api.client.post("/api/orgs", headers=owner).json()
    api.client.post(f"/api/orgs/{org['id']}/members", json={"email": "member@example.com"}, headers=owner)
    kb = api.client.post(
        f"/api/orgs/{org['id']}/knowledge-bases", json={"name": "Văn bản"}, headers=owner
    ).json()
    member_id = api.client.get("/api/me", headers=member).json()["user"]["id"]
    return {"owner": owner, "member": member, "member_id": member_id, "org": org["id"], "kb": kb["id"]}
