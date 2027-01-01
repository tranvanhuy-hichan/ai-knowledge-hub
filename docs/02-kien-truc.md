# Kiến trúc

## 1. Sơ đồ

```mermaid
flowchart LR
    Web[apps/web: Next.js :3100] -->|REST, SSE| API[apps/api: FastAPI :8100]
    API --> DB[(PostgreSQL + pgvector)]
    API --> Store[(MinIO)]
    API --> LLM[Ollama hoặc Gemini]
    Worker[worker xử lý tài liệu] --> DB
    Worker --> Store
    Worker --> LLM
```

API và worker là hai tiến trình chạy cùng một mã nguồn. Hàng đợi công việc nằm trong PostgreSQL, chưa cần Redis hay Celery.

## 2. Công nghệ

| Phần | Chọn | So với MeetMind |
|---|---|---|
| API | Python 3.12, FastAPI, Pydantic 2 | Giống |
| Truy cập dữ liệu | SQLAlchemy 2 async, asyncpg | Giống |
| Đổi schema | Alembic | **Khác**: MeetMind dùng `create_all` và tự thêm cột |
| Vector | pgvector, chỉ mục HNSW | **Khác**: MeetMind lưu vector dạng JSON, tính trong Python, không đủ cho cả kho tài liệu |
| Embedding | `bge-m3` (1024 chiều, đa ngữ) qua Ollama | |
| LLM | Giao diện tương thích OpenAI (Ollama, Gemini) | Giống |
| Lưu tệp | MinIO, hoặc thư mục cục bộ khi phát triển | Giống |
| Đọc tài liệu | pypdf; LibreOffice đổi DOCX, PPTX, XLSX sang PDF để có số trang | Giống |
| Web | Next.js 14, React 18, TypeScript, lucide-react | Giống |
| Gói | uv workspace, npm | Giống |

## 3. Cấu trúc thư mục

```text
ai-knowledge-hub/
  apps/
    api/src/knowledgehub/
      app/            main, settings, container, database, deps, security, worker
      common/         errors, pagination, text (bỏ dấu), dates, database
      integrations/   llm/, storage/, docproc/, email/, auth/
      modules/
        auth/  organization/  knowledge_base/  document/
        ingestion/  search/  chat/  dashboard/
          routers/  services/  repositories/  models/  schemas/  ports/
      prompts/        answer.v1.md
      migrations/
    web/src/
      app/            route của Next.js
      features/       knowledge-bases/  documents/  search/  chat/  orgs/  home/
      components/     layout/  ui/
      lib/            api.ts  types.ts  auth.tsx  hooks/
  infra/              docker/  config/  make/
  tests/              api/  architecture/
  compose.yaml  Makefile  pyproject.toml
```

## 4. Các tầng

`router → service → repository → model`

| Tầng | Làm | Không làm |
|---|---|---|
| router | đọc request, kiểm tra dữ liệu vào, trả response | nghiệp vụ, truy vấn |
| service | quy tắc nghiệp vụ, phân quyền | import FastAPI, SQLAlchemy, HTTP client |
| repository | truy vấn database | quyết định nghiệp vụ |

Dịch vụ ngoài (LLM, embedding, lưu tệp, email) đứng sau `ports`, lắp ghép tại `app/container.py`.
`tests/architecture` chặn import sai tầng, lấy từ `test_boundaries.py` của MeetMind.

`knowledge_base/services/access.py` là nơi duy nhất trả lời "ai được làm gì với kho nào".

## 5. Lấy lại từ MeetMind

Sao chép vào dự án này rồi chỉnh, không import chéo giữa hai repo.

| Phần | Mức sửa |
|---|---|
| `auth`, `organization` (đăng nhập, lời mời) | Ít, bỏ phần dính tới phiên họp |
| `integrations/llm`, `storage`, `docproc`, `email` | Ít; thêm trả lời dạng stream cho LLM |
| `common/errors`, `common/text` | Gần như giữ nguyên |
| `test_boundaries.py`, Dockerfile, Makefile | Đổi tên và đường dẫn |

## 6. Luồng xử lý tài liệu

```mermaid
sequenceDiagram
    participant W as Web
    participant A as API
    participant S as MinIO
    participant D as PostgreSQL
    participant K as Worker
    W->>A: POST tệp
    A->>A: kiểm tra quyền, loại tệp, kích thước
    A->>S: lưu tệp
    A->>D: document (queued) + job
    A-->>W: 201
    K->>D: lấy job (FOR UPDATE SKIP LOCKED)
    K->>S: tải tệp
    K->>K: trích chữ theo trang, chia đoạn
    K->>K: tạo embedding theo lô
    K->>D: ghi chunks, document = ready
```

- Đoạn khoảng 350 từ, chồng 50 từ, không vượt qua ranh giới trang. Con số này cần đo lại trên tài liệu thật.
- Job lỗi được thử tối đa 3 lần rồi đặt `failed`. Job bị treo quá 10 phút được nhận lại.
- Ghi chunks trong một transaction, xóa chunks cũ trước, nên chạy lại không bị trùng.
- PDF không có chữ thì đặt `failed` với lý do "tệp quét, chưa hỗ trợ OCR".

## 7. Luồng hỏi đáp

1. Lấy danh sách kho người dùng được xem, giao với phạm vi họ chọn.
2. Tạo embedding cho câu hỏi.
3. Truy vấn hai cách, **cả hai đều lọc theo danh sách kho ngay trong SQL**:
   vector (cosine) và toàn văn trên cột đã bỏ dấu.
4. Gộp bằng Reciprocal Rank Fusion, lấy 6 đoạn đầu.
5. Không đoạn nào đủ liên quan thì trả "không tìm thấy trong tài liệu", không gọi LLM.
6. Gửi LLM: hướng dẫn, các đoạn được đánh số, lịch sử gần nhất.
7. Stream câu trả lời về bằng SSE.
8. Chỉ giữ trích dẫn trỏ tới số đoạn có thật, rồi lưu tin nhắn và trích dẫn.

Lịch sử hội thoại được đọc lại thì trích dẫn tới tài liệu người dùng đã mất quyền phải được ẩn.
Câu trả lời cũ có thể chứa nội dung từ tài liệu đó, nên khi mất quyền một kho, các câu trả lời dùng kho đó cũng được ẩn.

## 8. Bảo mật

- Loại tệp kiểm tra theo nội dung, không tin phần đuôi. Tên tệp chỉ để hiển thị, khóa lưu trữ do server sinh.
- LibreOffice chạy với giới hạn thời gian, trong thư mục tạm riêng.
- Tải xuống đi qua API (kiểm quyền) rồi mới đọc từ MinIO.
- Giới hạn tần suất cho đăng nhập bằng mã và hỏi đáp.
- Câu trả lời của AI hiển thị như văn bản hoặc Markdown đã lọc HTML.
- Bí mật chỉ nằm trong `.env` đã gitignore. Thiếu `JWT_SECRET` thì không khởi động (MeetMind chỉ cảnh báo).

## 9. Chạy trên máy phát triển

| Dịch vụ | Cổng | Ghi chú |
|---|---|---|
| Web | 3100 | tránh cổng 3000 của MeetMind |
| API | 8100 | cổng 8000 đã dành cho Frappe và Lampcat, 8001 cho omnibiz |
| PostgreSQL | 5433 | container riêng có pgvector |
| MinIO | 9000 | tùy chọn; mặc định lưu tệp trong thư mục cục bộ |
| Ollama | 11434 | `bge-m3` và `qwen2.5:3b` |

Khi phát triển, PostgreSQL có pgvector chạy bằng Docker (`compose.yaml`) ở cổng **5433**, không dùng PostgreSQL cài trên máy.
Đã thử: `qwen3:4b` mất 40 đến 55 giây và lộ phần suy nghĩ vào câu trả lời, nên mặc định là `qwen2.5:3b`. Mô hình 3B còn yếu; cần đánh giá trên tài liệu thật trước khi dùng.

## 10. Kiểm thử

- Đơn vị: chia đoạn, gộp kết quả, quyền truy cập.
- API: chạy trên PostgreSQL thật (pgvector không chạy trên SQLite), LLM và embedding giả.
- Bắt buộc: người không có quyền không thấy kho, tài liệu, kết quả tìm và trích dẫn.
- Chất lượng trả lời: bộ 30 đến 50 câu hỏi có đáp án trên tài liệu thật, đo trước khi đổi cách chia đoạn hay mô hình.

## 11. Lộ trình

| Bước | Nội dung | Xong khi |
|---|---|---|
| 1 | Khung dự án, database, đăng nhập, tổ chức | đăng nhập và mời được thành viên |
| 2 | Kho, tải tệp, quyền | chia sẻ kho đúng quyền |
| 3 | Worker trích chữ, embedding | tài liệu chuyển sang `ready` |
| 4 | Tìm kiếm | ra đúng đoạn, đúng trang, đúng quyền |
| 5 | Hỏi đáp có trích dẫn | đạt bộ câu hỏi đánh giá |
| 6 | Tổng quan, đóng gói Docker | chạy được bằng một lệnh |

Giao diện làm song song từng bước, theo các màn hình của bản mẫu.
