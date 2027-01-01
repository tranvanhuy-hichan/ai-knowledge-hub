import json

from knowledgehub.modules.wiki.services.names import excerpts, parse_answer
from tests.api.test_permissions import _upload


class NamingModel:
    """Finds only the names it was told to look for, and adds one that is nowhere in the text."""

    model = "fake"

    def __init__(self, names: list[str]) -> None:
        self.names = names

    async def stream(self, messages: list[dict]):
        text = messages[-1]["content"]
        listed = [{"name": name, "type": "person", "summary": "Một người."} for name in self.names if name in text]
        listed.append({"name": "Người Bịa Đặt", "type": "person", "summary": ""})
        yield "Kết quả: " + json.dumps(listed, ensure_ascii=False)


def _build_wiki(api, model) -> None:
    api.run_worker()
    api.container.wiki_builder._model = model
    while api.client.portal.call(api.container.wiki_builder.run_next):
        pass


def _pages(api, headers, org, **params):
    return api.client.get(f"/api/orgs/{org}/wiki", headers=headers, params=params).json()["items"]


def test_documents_make_linked_pages_for_those_who_may_read_them(api, office):
    owner, member, org, kb = office["owner"], office["member"], office["org"], office["kb"]
    _upload(api, owner, kb, "mot.txt", "Ông Trần Văn An phụ trách dự án.\nLê Thị Bình hỗ trợ.".encode())
    _build_wiki(api, NamingModel(["Trần Văn An"]))
    # Bình had no page when the first document was read; the second one makes it and finds the first again
    _upload(api, owner, kb, "hai.txt", "Lê Thị Bình làm việc với trần văn an.".encode())
    _build_wiki(api, NamingModel(["Lê Thị Bình"]))

    pages = {page["title"]: page for page in _pages(api, owner, org)}
    assert set(pages) == {"Trần Văn An", "Lê Thị Bình"}
    assert (pages["Trần Văn An"]["documentCount"], pages["Lê Thị Bình"]["documentCount"]) == (2, 2)
    assert [page["title"] for page in _pages(api, owner, org, keyword="tran van")] == ["Trần Văn An"]

    assert pages["Trần Văn An"]["description"] == "Một người."

    url = f"/api/wiki/{pages['Trần Văn An']['id']}"
    detail = api.client.get(url, headers=owner).json()
    lines = [item["text"] for source in detail["sources"] for item in source["excerpts"]]
    assert sorted(lines) == ["Lê Thị Bình làm việc với trần văn an.", "Ông Trần Văn An phụ trách dự án."]
    # each part is headed by what the document calls itself, not by its file name
    assert "mot.txt" not in [source["heading"] for source in detail["sources"]]
    assert [item["title"] for item in detail["related"]] == ["Lê Thị Bình"]

    # the knowledge base is private: the plain member learns nothing, not even the names
    assert _pages(api, member, org) == []
    assert api.client.get(url, headers=member).status_code == 404
    assert api.client.get(f"/api/orgs/{org}/wiki-names", headers=member).json() == []

    assert api.client.delete(url, headers=owner).status_code == 204
    assert [page["title"] for page in _pages(api, owner, org)] == ["Lê Thị Bình"]


def test_only_proper_names_that_are_in_the_text_become_pages():
    source = "Bác Tô Lâm và Kế toán trưởng làm việc tại Hà Nội."
    answer = json.dumps([
        {"name": "Bác Tô Lâm", "type": "person"}, {"name": "Kế toán trưởng", "type": "person"},
        {"name": "Hà Nội", "type": "place"}, {"name": "Đà Nẵng", "type": "place"},
    ], ensure_ascii=False)
    assert [item.title for item in parse_answer(answer, source)] == ["Tô Lâm", "Hà Nội"]
    assert parse_answer("không có gì", source) == []
    assert excerpts([(1, "Tiêu đề\nBác  Tô Lâm đến.\nDòng khác")], "Tô Lâm") == [
        {"page_number": 1, "text": "Bác Tô Lâm đến."}
    ]


def test_the_graph_joins_subjects_of_the_same_document_for_readers_only(api, office):
    owner, member, org, kb = office["owner"], office["member"], office["org"], office["kb"]
    _upload(api, owner, kb, "mot.txt", "Trần Văn An làm việc với Lê Thị Bình.".encode())
    _build_wiki(api, NamingModel(["Trần Văn An", "Lê Thị Bình"]))
    graph = api.client.get(f"/api/orgs/{org}/wiki-graph", headers=owner).json()
    assert (len(graph["nodes"]), [link["weight"] for link in graph["links"]]) == (2, [1])
    assert api.client.get(f"/api/orgs/{org}/wiki-graph", headers=member).json() == {"nodes": [], "links": []}
