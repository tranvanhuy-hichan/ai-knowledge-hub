import logging
from dataclasses import dataclass

from knowledgehub.common.errors import Invalid, ModelUnavailable
from knowledgehub.common.ports import Embedder, Reranker
from knowledgehub.common.text import fold, words
from knowledgehub.modules.knowledge_base.services.access import AccessService
from knowledgehub.modules.search.repositories.search import SearchRepository

_CANDIDATES = 30
_RRF_K = 60
_MAX_WORDS = 30
_KEYWORD_SHARE = 0.6
_RERANKED = 8  # the reranker reads every pair on the CPU, about a second per long passage
log = logging.getLogger(__name__)
# words (accents removed) too common to say anything about the subject
_STOP = set(
    (
        "la cua va co cac cho duoc khong nhung mot nhu the nao gi ve trong voi den tu khi thi ay nay do "
        "bao nhieu hay toi ban xin vui long"
    ).split()
)


@dataclass
class Hit:
    chunk_id: object
    document_id: object
    document_name: str
    kb_id: object
    page_number: int
    content: str
    score: float = 0.0


class SearchService:
    def __init__(
        self,
        repository: SearchRepository,
        access: AccessService,
        embedder: Embedder,
        min_similarity: float,
        reranker: Reranker | None = None,
        rerank_min_score: float = 0.0,
    ) -> None:
        self._repository = repository
        self._access = access
        self._embedder = embedder
        self._min_similarity = min_similarity
        self._reranker = reranker
        self._rerank_min_score = rerank_min_score

    async def allowed_kb_ids(self, org_id, user_id, wanted: list) -> list:
        readable = await self._access.readable_kb_ids(org_id, user_id)
        if not wanted:
            return readable
        return [kb_id for kb_id in readable if kb_id in wanted]

    async def search(self, org_id, user_id, query: str, kb_ids: list, limit: int) -> list[Hit]:
        query = query.strip()
        if not query or len(query) > 1000:
            raise Invalid("Nội dung tìm kiếm cần từ 1 đến 1000 ký tự")
        allowed = await self.allowed_kb_ids(org_id, user_id, kb_ids)
        return await self.find(allowed, query, limit)

    async def find(self, kb_ids: list, query: str, limit: int, document_id=None) -> list[Hit]:
        """`kb_ids` must already be limited to what the user may read."""
        if not kb_ids:
            return []
        terms = [word for word in words(query) if len(word) > 1 and word not in _STOP][:_MAX_WORDS]
        vector = await self._embedder.embed_query(query)
        by_meaning = await self._repository.by_meaning(kb_ids, vector, self._embedder.model, _CANDIDATES, document_id)
        close = [row for row in by_meaning if row.score >= self._min_similarity]
        by_words = []
        if terms:
            rows = await self._repository.by_words(kb_ids, terms, _CANDIDATES, document_id)
            by_words = [row for row in rows if _covers(row.content, terms)]
        hits = await self._reorder(query, _merge(close, by_words))
        return hits[: max(1, min(limit, 20))]

    async def _reorder(self, query: str, hits: list[Hit]) -> list[Hit]:
        """Without the reranker the search still answers, in the order the two searches gave."""
        # Vietnamese typed without accents scores near zero for every passage, even the right one
        if self._reranker is None or not hits or fold(query) == query.lower():
            return hits
        best = hits[:_RERANKED]
        try:
            scores = await self._reranker.rerank(query, [hit.content for hit in best])
        except ModelUnavailable as error:
            log.warning("search not reranked: %s", error)
            return hits
        for hit, score in zip(best, scores, strict=True):
            hit.score = score
        relevant = [hit for hit in best if hit.score >= self._rerank_min_score]
        return sorted(relevant, key=lambda item: item.score, reverse=True)

    async def opening(self, kb_ids: list, document_id, limit: int) -> list[Hit]:
        """The first passages of one document, if the user may read it."""
        return _merge(await self._repository.opening(kb_ids, document_id, limit))


def _covers(content: str, terms: list[str]) -> bool:
    """One shared word is chance; most of the words of the question is a real match."""
    found = set(words(content))
    wanted = set(terms)
    return len(wanted & found) >= len(wanted) * _KEYWORD_SHARE


def _merge(*rankings: list) -> list[Hit]:
    """Reciprocal rank fusion: the two kinds of score cannot be compared, their ranks can."""
    hits: dict = {}
    for ranking in rankings:
        for rank, row in enumerate(ranking):
            hit = hits.get(row.chunk_id)
            if hit is None:
                hit = Hit(row.chunk_id, row.document_id, row.document_name, row.kb_id, row.page_number, row.content)
                hits[row.chunk_id] = hit
            hit.score += 1 / (_RRF_K + rank + 1)
    return sorted(hits.values(), key=lambda item: item.score, reverse=True)
