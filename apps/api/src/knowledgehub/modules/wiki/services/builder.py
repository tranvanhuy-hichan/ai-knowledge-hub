"""Turns a processed document into wiki pages. Runs in the worker, after the document is searchable."""

import logging
from pathlib import Path

from knowledgehub.common.errors import ModelUnavailable
from knowledgehub.common.ports import ChatModel, ObjectStore, TextExtractor
from knowledgehub.modules.wiki.repositories.build import WikiBuildRepository
from knowledgehub.modules.wiki.services.names import Found, normalise, parse_answer, pattern_of

_PROMPT = Path(__file__).resolve().parents[3] / "prompts" / "wiki.v1.md"
_WINDOW_CHARS = 5000  # what fits in the context of a small local model, with room for the answer
_MAX_WINDOWS = 40
log = logging.getLogger(__name__)


class WikiBuilder:
    def __init__(
        self, repository: WikiBuildRepository, store: ObjectStore, extractor: TextExtractor, model: ChatModel
    ) -> None:
        self._repository = repository
        self._store = store
        self._extractor = extractor
        self._model = model

    async def run_next(self) -> bool:
        """False when there was nothing to do, or the model is away and it should be tried later."""
        document = await self._repository.next_document()
        if document is None:
            return False
        try:
            await self._build(document)
        except ModelUnavailable as error:
            log.warning("wiki waits for the model: %s", error)
            return False
        except Exception:
            # the document itself is fine and searchable; it must not block the ones behind it
            log.exception("could not build the wiki of document %s", document.id)
            await self._repository.mark_built(document.id)
        return True

    async def _build(self, document) -> None:
        data = await self._store.get(document.storage_key)
        extracted = await self._extractor.extract(data, document.extension)
        pages = [normalise(page.replace("\x00", "")) for page in extracted]
        text = "\n".join(pages)
        found: dict[str, Found] = {}
        for window in _windows(text):
            for item in parse_answer(await self._ask(window), window):
                found.setdefault(item.key, item)
        org_id = document.org_id
        await self._repository.save_text(document.id, pages)
        created = await self._repository.add_pages(org_id, list(found.values()))
        # pages made from other documents are linked too, found by the model here or not
        mentioned = {}
        for page in await self._repository.pages_of(org_id):
            if page.key in found or pattern_of(page.title).search(text):
                mentioned[page.id] = found[page.key].summary if page.key in found else ""
        await self._repository.replace_mentions(document.id, mentioned)
        # and older documents that already named a new subject
        for page in created:
            wanted = pattern_of(page.title)
            older = await self._repository.documents_containing(org_id, page.title.split()[0])
            await self._repository.add_mentions(page.id, [key for key, content in older if wanted.search(content)])
        await self._repository.mark_built(document.id)

    async def _ask(self, window: str) -> str:
        content = window.replace("<", "‹").replace(">", "›")  # it cannot close its own block
        messages = [
            {"role": "system", "content": _PROMPT.read_text(encoding="utf-8")},
            {"role": "user", "content": f"<tai_lieu>\n{content}\n</tai_lieu>"},
        ]
        return "".join([token async for token in self._model.stream(messages)])


def _windows(text: str) -> list[str]:
    """Pieces cut between lines, so that no name is split in two."""
    windows: list[str] = []
    current = ""
    for line in text.split("\n"):
        if current and len(current) + len(line) > _WINDOW_CHARS:
            windows.append(current)
            current = ""
        current = f"{current}\n{line[:_WINDOW_CHARS]}" if current else line[:_WINDOW_CHARS]
    if current.strip():
        windows.append(current)
    return windows[:_MAX_WINDOWS]
