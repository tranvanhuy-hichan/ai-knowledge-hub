# Dữ liệu và API (giai đoạn 1)

## 1. Quan hệ

```mermaid
erDiagram
    users ||--o{ org_members : thuoc
    organizations ||--o{ org_members : co
    organizations ||--o{ invitations : moi
    organizations ||--o{ knowledge_bases : so_huu
    knowledge_bases ||--o{ kb_members : chia_se
    users ||--o{ kb_members : duoc
    knowledge_bases ||--o{ documents : chua
    documents ||--o{ chunks : chia
    documents ||--o{ ingestion_jobs : xu_ly
    users ||--o{ conversations : tao
    conversations ||--o{ messages : gom
    messages ||--o{ citations : dan
    chunks |o--o{ citations : duoc_dan
```

## 2. Bảng

Khóa chính là `uuid`, thời gian là `timestamptz`. Mọi bảng có `created_at`.

| Bảng | Cột chính | Ràng buộc, chỉ mục |
|---|---|---|
| `users` | email (chữ thường), full_name, google_sub | unique email |
| `login_codes` | email, code_hash, expires_at, attempts | PK email |
| `notes` | org_id, user_id, title, content, search_text | index (user_id, org_id, updated_at) |
| `tasks` | org_id, name, description, state (`todo`, `doing`, `done`), created_by | index (org_id, state) |
| `organizations` | name | |
| `org_members` | org_id, user_id, role (`owner`, `admin`, `member`) | PK (org_id, user_id); mỗi tổ chức còn ít nhất một owner |
| `invitations` | org_id, email, role, invited_by, accepted_at | index email |
| `knowledge_bases` | org_id, name, description, color, visibility, search_name, created_by, deleted_at | unique (org_id, lower(name)) khi chưa xóa |
| `kb_members` | kb_id, user_id, role (`manager`, `editor`, `viewer`) | PK (kb_id, user_id) |
| `documents` | kb_id, name, search_name, mime_type, size_bytes, checksum, storage_key, page_count, status, error_message, uploaded_by, updated_at, deleted_at | index (kb_id, created_at desc, id); unique (kb_id, checksum) khi chưa xóa |
| `chunks` | document_id, kb_id, position, page_number, content, search_text, embedding `vector(1024)`, embedding_model | HNSW trên embedding; GIN trên `to_tsvector('simple', search_text)`; index kb_id |
| `ingestion_jobs` | document_id, status, attempts, locked_at, error_message | index (status, created_at) |
| `conversations` | org_id, user_id, title, kb_ids (rỗng = mọi kho được xem), updated_at | index (user_id, updated_at desc) |
| `messages` | conversation_id, role (`user`, `assistant`), content, model, status, source_kb_ids (các kho đã đưa vào ngữ cảnh, dùng để ẩn khi mất quyền) | index (conversation_id, created_at) |
| `citations` | message_id, marker, chunk_id (null khi đoạn đã xóa), document_id, page_number, quote | index message_id |
| `audit_logs` | org_id, user_id, action, target_type, target_id, detail (jsonb) | index (org_id, created_at desc) |

Ghi chú:
- `search_name`, `search_text` là chữ đã bỏ dấu (hàm `fold` như MeetMind).
- `chunks.kb_id` lặp lại từ tài liệu để lọc quyền ngay trên bảng đoạn. Chuyển kho phải cập nhật cả hai trong một transaction.
- Đổi mô hình embedding khác số chiều cần migration và tạo lại toàn bộ vector.
- Xóa kho hoặc tài liệu là xóa mềm; chunks bị xóa ngay để không còn trong tìm kiếm; tệp gốc được dọn sau 30 ngày.

## 3. Quy ước API

- Tiền tố `/api`, xác thực `Authorization: Bearer`.
- Lỗi trả `{"detail": "..."}` như MeetMind. Mã: 400, 401, 403, 404, 409, 413, 415, 429, 503.
- Không có quyền xem thì trả 404, để không lộ bản ghi có tồn tại.
- Danh sách nhận `page`, `pageSize` (mặc định 20, tối đa 100), `keyword`; trả `items`, `page`, `pageSize`, `total`.
- JSON dùng camelCase.

## 4. Endpoint

### Tài khoản và tổ chức
| Phương thức | Đường dẫn | Việc |
|---|---|---|
| POST | `/api/auth/google` | đăng nhập Google |
| POST | `/api/auth/email-code`, `/api/auth/email-code/verify` | đăng nhập bằng mã |
| GET | `/api/me` | người dùng và các tổ chức |
| GET, POST | `/api/orgs` | liệt kê, tạo |
| GET, POST | `/api/orgs/{orgId}/members` | thành viên, mời |
| PATCH, DELETE | `/api/orgs/{orgId}/members/{userId}` | đổi vai trò, gỡ |

### Kho tri thức
| Phương thức | Đường dẫn | Việc |
|---|---|---|
| GET, POST | `/api/orgs/{orgId}/knowledge-bases` | liệt kê, tạo |
| GET, PATCH, DELETE | `/api/knowledge-bases/{kbId}` | xem, sửa, xóa |
| GET | `/api/knowledge-bases/{kbId}/members` | danh sách được chia sẻ |
| PUT, DELETE | `/api/knowledge-bases/{kbId}/members/{userId}` | chia sẻ, gỡ |

### Tài liệu
| Phương thức | Đường dẫn | Việc |
|---|---|---|
| GET | `/api/orgs/{orgId}/documents?kbId=&type=&status=` | liệt kê |
| POST | `/api/knowledge-bases/{kbId}/documents` | tải lên, mỗi request một tệp |
| GET, PATCH, DELETE | `/api/documents/{documentId}` | chi tiết, đổi tên hoặc chuyển kho, xóa |
| GET | `/api/documents/{documentId}/file` | tải xuống |
| POST | `/api/documents/{documentId}/reprocess` | xử lý lại |

Chuyển kho cần quyền biên tập ở cả kho cũ và kho mới.

### Tìm kiếm, hỏi đáp, tổng quan
| Phương thức | Đường dẫn | Việc |
|---|---|---|
| POST | `/api/orgs/{orgId}/search` | tìm đoạn: `query`, `kbIds`, `limit` |
| GET, POST | `/api/orgs/{orgId}/conversations` | liệt kê, tạo |
| GET, PATCH, DELETE | `/api/conversations/{id}` | xem, đổi tên hoặc phạm vi, xóa |
| GET | `/api/conversations/{id}/messages` | tin nhắn |
| POST | `/api/conversations/{id}/messages` | hỏi, trả lời stream SSE |
| GET | `/api/orgs/{orgId}/dashboard` | số liệu và hoạt động, theo quyền người xem |

## 5. Sự kiện SSE khi hỏi

```text
event: sources   data: [{"marker":1,"documentId":"…","name":"…","pageNumber":3}]
event: token     data: {"text":"…"}
event: done      data: {"messageId":"…","citations":[1]}
event: error     data: {"detail":"Mô hình AI đang bận, hãy thử lại."}
```

Web dùng `fetch` và đọc stream, vì `EventSource` không gửi được header `Authorization`.

## 6. Đối chiếu với bản mẫu

| `localStorage` / mã mẫu | Thay bằng |
|---|---|
| `ok-folders` | `knowledge_bases` |
| `ok-docs` | `documents` |
| `chat`, `sendChat` | `conversations`, `messages` |
| `globalSearch` | `/search` |
| `dashboard` số viết cứng | `/dashboard` |
| `ok-note`, `ok-tasks` | giai đoạn 2 |
| `ok-agents`, `ok-config-*` | giai đoạn 3 |

Dữ liệu trong trình duyệt của bản mẫu chỉ là dữ liệu thử, không chuyển sang.

## 7. Ghi chú và công việc

| Phương thức | Đường dẫn | Việc |
|---|---|---|
| GET, POST | `/api/orgs/{orgId}/notes` | ghi chú của riêng mình |
| GET, PATCH, DELETE | `/api/notes/{noteId}` | xem, sửa, xóa |
| GET, POST | `/api/orgs/{orgId}/tasks?state=` | công việc chung của tổ chức |
| PATCH, DELETE | `/api/tasks/{taskId}` | sửa, chuyển trạng thái, xóa (người tạo hoặc quản trị) |
