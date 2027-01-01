import asyncio

from knowledgehub.common.errors import ModelUnavailable
from knowledgehub.modules.search.services.search import Hit, SearchService


class FakeReranker:
    def __init__(self, scores: dict | None) -> None:
        self.scores = scores

    async def rerank(self, query: str, passages: list[str]) -> list[float]:
        if self.scores is None:
            raise ModelUnavailable("off")
        return [self.scores[passage] for passage in passages]


def _reorder(scores: dict | None, question: str = "câu hỏi") -> list[str]:
    hits = [Hit(number, number, "a", 1, 1, text, 1 / number) for number, text in enumerate(["một", "hai", "ba"], 1)]
    service = SearchService(None, None, None, 0.5, FakeReranker(scores), 0.1)
    return [hit.content for hit in asyncio.run(service._reorder(question, hits))]


def test_reranker_orders_passages_and_drops_unrelated_ones():
    assert _reorder({"một": 0.2, "hai": 0.9, "ba": 0.01}) == ["hai", "một"]


def test_search_keeps_its_own_order_when_the_reranker_is_off():
    assert _reorder(None) == ["một", "hai", "ba"]


def test_question_without_accents_is_not_reranked():
    assert _reorder({"một": 0.0, "hai": 0.0, "ba": 0.0}, "cau hoi") == ["một", "hai", "ba"]
