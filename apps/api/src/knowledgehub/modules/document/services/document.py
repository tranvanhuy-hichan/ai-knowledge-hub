import hashlib
import uuid

from knowledgehub.common.errors import Conflict, Invalid, NotFound, TooLarge
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.common.ports import ObjectStore, TextExtractor
from knowledgehub.common.text import fold, require_text
from knowledgehub.modules.audit.repositories.audit import AuditRepository
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.document.repositories.document import DocumentRepository
from knowledgehub.modules.document.services.file_type import detect_extension
from knowledgehub.modules.knowledge_base.services.access import AccessService


class DocumentService:
    def __init__(
        self,
        repository: DocumentRepository,
        access: AccessService,
        store: ObjectStore,
        audit: AuditRepository,
        converter: TextExtractor,
        max_bytes: int,
    ) -> None:
        self._repository = repository
        self._access = access
        self._store = store
        self._audit = audit
        self._converter = converter
        self.max_bytes = max_bytes

    async def list_page(
        self, org_id, user_id, kb_id, keyword: str, extension: str, status: str, pagination: Pagination,
        sort: str = "newest",
    ) -> Page:
        kb_ids = await self._access.readable_kb_ids(org_id, user_id)
        if kb_id is not None:
            kb_ids = [item for item in kb_ids if item == kb_id]
        items, total = await self._repository.page(
            kb_ids, keyword, extension, status, pagination.page_size, pagination.offset, sort
        )
        return make_page(items, total, pagination)

    async def get(self, document_id, user_id) -> Document:
        document, kb = await self._require(document_id, user_id, "viewer")
        document.kb_name = kb.name
        document.org_id = kb.org_id
        document.my_role = kb.my_role
        return document

    async def upload(self, kb_id, user_id, filename: str, data: bytes) -> Document:
        kb = await self._access.require_kb(kb_id, user_id, "editor")
        name = require_text(filename.replace("\\", "/").rsplit("/", 1)[-1], 255, "Tên tệp")
        if not data:
            raise Invalid("Tệp rỗng")
        if len(data) > self.max_bytes:
            raise TooLarge(f"Tệp lớn hơn {self.max_bytes // 1024 // 1024} MB")
        extension = detect_extension(name, data)
        checksum = hashlib.sha256(data).hexdigest()
        if await self._repository.find_duplicate(kb_id, checksum) is not None:
            raise Conflict("Kho đã có tệp với nội dung này")
        storage_key = f"documents/{uuid.uuid4().hex}.{extension}"
        await self._store.put(storage_key, data)
        document = Document(
            kb_id=kb_id, name=name, search_name=fold(name), extension=extension,
            size_bytes=len(data), checksum=checksum, storage_key=storage_key, uploaded_by=user_id,
        )
        saved = await self._repository.insert_with_job(document)
        await self._audit.add(kb.org_id, user_id, "document.uploaded", kb_id, name)
        saved.kb_name = kb.name
        return saved

    async def update(self, document_id, user_id, name: str, kb_id) -> Document:
        document, old_kb = await self._require(document_id, user_id, "editor")
        new_kb = await self._access.require_kb(kb_id, user_id, "editor")
        if new_kb.org_id != old_kb.org_id:
            raise Invalid("Không chuyển tài liệu sang tổ chức khác được")
        name = require_text(name, 255, "Tên tài liệu")
        await self._repository.rename_and_move(document.id, name, fold(name), kb_id)
        await self._audit.add(new_kb.org_id, user_id, "document.updated", kb_id, name)
        return await self.get(document_id, user_id)

    async def delete(self, document_id, user_id) -> None:
        document, kb = await self._require(document_id, user_id, "editor")
        await self._repository.soft_delete(document.id)
        await self._audit.add(kb.org_id, user_id, "document.deleted", kb.id, document.name)

    async def download(self, document_id, user_id) -> tuple[str, bytes]:
        document, _ = await self._require(document_id, user_id, "viewer")
        return document.name, await self._store.get(document.storage_key)

    async def preview(self, document_id, user_id) -> tuple[str, bytes]:
        """The original in a form a browser can show: text as it is, everything else as PDF."""
        document, _ = await self._require(document_id, user_id, "viewer")
        data = await self._store.get(document.storage_key)
        if document.extension in ("txt", "md"):
            return "text/plain; charset=utf-8", data
        if document.extension == "pdf":
            return "application/pdf", data
        return "application/pdf", await self._converter.to_pdf(data, document.extension)

    async def reprocess(self, document_id, user_id) -> None:
        document, _ = await self._require(document_id, user_id, "editor")
        if document.status in ("queued", "processing"):
            raise Conflict("Tài liệu đang được xử lý")
        await self._repository.requeue(document.id)

    async def _require(self, document_id, user_id, needed: str):
        document = await self._repository.get(document_id)
        if document is None:
            raise NotFound("Không tìm thấy tài liệu")
        kb = await self._access.require_kb(document.kb_id, user_id, needed)
        return document, kb
