from knowledgehub.common.errors import NotFound
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.modules.knowledge_base.services.access import AccessService
from knowledgehub.modules.organization.services.organization import OrganizationService
from knowledgehub.modules.wiki.repositories.wiki import WikiRepository
from knowledgehub.modules.wiki.services.names import excerpts, heading_of

_MAX_NAMES = 2000
_MAX_SOURCES = 30
_MAX_RELATED = 20
_MAX_NODES = 150
_MAX_LINKS = 600


class WikiService:
    def __init__(
        self,
        repository: WikiRepository,
        access: AccessService,
        organizations: OrganizationService,
    ) -> None:
        self._repository = repository
        self._access = access
        self._organizations = organizations

    async def list_page(self, org_id, user_id, keyword: str, kind: str, pagination: Pagination) -> Page:
        kb_ids = await self._access.readable_kb_ids(org_id, user_id)
        items, total = await self._repository.page(
            org_id, kb_ids, keyword, kind, pagination.page_size, pagination.offset
        )
        return make_page(await self._rows(items, kb_ids), total, pagination)

    async def _rows(self, items: list, kb_ids: list) -> list[dict]:
        """The lines of the table, each with what a readable document says the subject is."""
        mentions = await self._repository.mentions_of([item.id for item in items], kb_ids)
        rows = []
        for item in items:
            said = [mention.summary for mention in mentions if mention.page_id == item.id]
            rows.append({
                "id": item.id, "title": item.title, "kind": item.kind, "updated_at": item.updated_at,
                "document_count": item.document_count, "description": max(said, key=len, default=""),
            })
        return rows

    async def names(self, org_id, user_id) -> list:
        """What to turn into links, on any screen of this person."""
        kb_ids = await self._access.readable_kb_ids(org_id, user_id)
        return await self._repository.names(org_id, kb_ids, _MAX_NAMES)

    async def graph(self, org_id, user_id) -> dict:
        """The subjects most written about, joined when a document names both."""
        kb_ids = await self._access.readable_kb_ids(org_id, user_id)
        nodes = await self._repository.names(org_id, kb_ids, _MAX_NODES)
        links = await self._repository.links([node.id for node in nodes], kb_ids, _MAX_LINKS)
        return {"nodes": nodes, "links": links}

    async def get(self, page_id, user_id) -> dict:
        page, sources, kb_ids = await self._require(page_id, user_id)
        document_ids = [source.id for source in sources]
        texts: dict = {}
        for row in await self._repository.texts(document_ids):
            texts.setdefault(row.document_id, []).append((row.number, row.content))
        return {
            "id": page.id, "org_id": page.org_id, "title": page.title, "kind": page.kind,
            "sources": [
                {
                    "document_id": source.id, "summary": source.summary,
                    # a file name says little; the name is only for a document without any text line
                    "heading": heading_of(texts.get(source.id, [])) or source.name,
                    "excerpts": excerpts(texts.get(source.id, []), page.title),
                }
                for source in sources
            ],
            "related": await self._repository.related(page, kb_ids, document_ids, _MAX_RELATED),
        }

    async def hide(self, page_id, user_id) -> None:
        page, _, _ = await self._require(page_id, user_id)
        await self._organizations.require_admin(page.org_id, user_id)
        await self._repository.hide(page.id)

    async def _require(self, page_id, user_id):
        """A page exists for someone only while a document they may read names its subject."""
        page = await self._repository.get(page_id)
        if page is not None:
            kb_ids = await self._access.readable_kb_ids(page.org_id, user_id)
            sources = await self._repository.sources(page, kb_ids, _MAX_SOURCES)
            if sources:
                return page, sources, kb_ids
        raise NotFound("Không tìm thấy trang")
