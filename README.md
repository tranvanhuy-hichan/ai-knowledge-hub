# KnowledgeHub

Kho tri thức AI cho một doanh nghiệp hoặc cơ quan: tải tài liệu lên, tìm lại, hỏi đáp có dẫn nguồn, soạn thảo
văn bản và theo dõi công việc. Backend FastAPI, giao diện Next.js, PostgreSQL với pgvector. Mô hình AI chạy ngay
trên máy của đơn vị.

> **Mã nguồn công khai để tham khảo, không được dùng cho mục đích thương mại.** Xem [Giấy phép](#giấy-phép).

![Knowledge Hub trên máy tính và điện thoại](docs/images/00-thumbnail.webp)

## Tính năng

**Tri thức**
- Kho tài liệu có màu và quyền truy cập riêng (riêng tư, cả đơn vị, mời từng người).
- Tải lên nhiều tệp hoặc cả thư mục một lần.
- Đọc PDF, DOCX, XLSX, PPTX, TXT, MD; PDF scan được nhận chữ bằng OCR (tiếng Việt và tiếng Anh).
- Đọc file gốc ngay trong trang (PDF.js: phóng to, bôi đen, sao chép), tóm tắt, hỏi riêng một tài liệu, so sánh hai tài liệu.
- **Kho tri thức tự tạo (kiểu wiki):** AI nhận ra người, tổ chức, địa danh trong tài liệu và lập trang cho từng tên, gom các đoạn trích từ
  mọi tài liệu nhắc tới; tên đã có trang hiện thành liên kết. Ai chỉ thấy nội dung từ tài liệu mình được đọc.
- Sơ đồ liên kết giữa người, tổ chức, địa danh, dự án được nhắc trong cùng tài liệu.
- Tìm theo nghĩa kết hợp tìm theo từ khóa, gõ có dấu hay không dấu đều được; kết quả được xếp hạng lại bằng reranker.

**Trợ lý AI**
- Hỏi đáp trên tài liệu bạn được quyền đọc, câu trả lời kèm tên tài liệu và số trang.
- Đổi tên, sao chép, xuất hội thoại.
- Soạn thảo văn bản trên trang A4: mẫu theo thể thức hành chính, tự lưu, trợ lý AI viết và sửa đoạn đang chọn,
  xuất Word, in hoặc lưu PDF, lưu vào kho.

**Làm việc**
- Công việc dạng Kanban kéo thả: Cần làm, Đang làm, Chờ duyệt, Hoàn thành; mức độ, hạn, tiến độ, tệp đính kèm,
  trao đổi; người giao duyệt hoặc trả lại.
- Ghi chú có định dạng, ghim, gắn màu; lưu vào kho để trợ lý tra được hoặc tạo công việc từ ghi chú.
- Thông báo khi được giao việc, có cập nhật hoặc được chia sẻ kho.
- Xác nhận đã đọc: yêu cầu đọc một văn bản kèm hạn, theo dõi ai đã đọc và chưa đọc, gửi nhắc; số văn bản chưa đọc hiện cạnh mục Tài liệu.
- Giao diện sáng, tối hoặc theo máy, chọn trong menu tài khoản.
- Dùng được trên điện thoại và cài như một ứng dụng (cần HTTPS khi không chạy trên localhost).

**Quản trị**
- Quản trị viên tạo tài khoản và cấp quyền từng kho (xem, biên tập, quản lý).
- Thống kê theo 7 ngày đến 12 tháng, biểu đồ, giờ sử dụng, xuất CSV.
- Nhật ký thao tác.

Mỗi bản cài chỉ phục vụ **một đơn vị**: người đăng nhập đầu tiên là chủ sở hữu, người sau phải được mời.

## Hình ảnh

Chụp với dữ liệu mẫu.

### Kho tri thức và hỏi đáp

| **Sơ đồ liên kết** | **Hỏi đáp có dẫn nguồn** |
|---|---|
| ![Sơ đồ liên kết](docs/images/01-so-do.webp) | ![Hỏi đáp có dẫn nguồn](docs/images/02-hoi-dap.webp) |

| **Trang tri thức** | **Danh sách tri thức** |
|---|---|
| ![Trang tri thức](docs/images/03-tri-thuc.webp) | ![Danh sách tri thức](docs/images/13-wiki.webp) |

### Tài liệu

| **Kho tài liệu** | **Tài liệu** |
|---|---|
| ![Kho tài liệu](docs/images/12-kho-tai-lieu.webp) | ![Tài liệu](docs/images/07-tai-lieu.webp) |

| **Đọc PDF** | **Soạn thảo văn bản** |
|---|---|
| ![Đọc PDF](docs/images/08-doc-pdf.webp) | ![Soạn thảo văn bản](docs/images/09-soan-thao.webp) |

### Công việc và quản trị

| **Tổng quan** | **Công việc** |
|---|---|
| ![Tổng quan](docs/images/04-tong-quan.webp) | ![Công việc](docs/images/05-cong-viec.webp) |

| **Ghi chú** | **Thống kê** |
|---|---|
| ![Ghi chú](docs/images/10-ghi-chu.webp) | ![Thống kê](docs/images/11-thong-ke.webp) |

### Trên điện thoại

![Giao diện trên điện thoại](docs/images/06-dien-thoai.webp)

## Công nghệ

| Phần | Dùng |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2 (async), Alembic, JWT, SSE |
| Dữ liệu | PostgreSQL, pgvector, full-text search; file lưu trên đĩa hoặc MinIO |
| Giao diện | Next.js 14, React 18, TanStack Query, TipTap, Recharts, dnd-kit, PDF.js, Lucide |
| AI | Ollama, llama.cpp, các mô hình Qwen3 0.6B và 4B |

## Cần có

- Linux, Docker, [uv](https://docs.astral.sh/uv/), Node 20 trở lên.
- [Ollama](https://ollama.com) đang chạy.
- LibreOffice (`soffice`) để đọc DOCX, XLSX, PPTX.
- `tesseract-ocr`, `tesseract-ocr-vie`, `poppler-utils` nếu cần đọc bản scan.
- [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) cho reranker (có thể bỏ qua, xem bên dưới).

Cấu hình đã chạy thử: card NVIDIA 4 GB VRAM; mô hình trả lời chạy phần lớn trên GPU, embedding và reranker
chạy trên CPU.

## Chạy khi phát triển

### 1. Tải mô hình

```bash
ollama pull qwen3-embedding:0.6b
ollama create qwen3-embedding-0.6b-cpu -f infra/qwen3-embedding.Modelfile
ollama pull qwen3:4b-instruct-2507-q4_K_M
ollama create qwen3-4b-instruct-8k -f infra/qwen3-4b-instruct.Modelfile
```

Reranker: giải nén `llama-server` bản b13865 vào `~/Dev/services/llama-cpp/llama-b13865`, đặt
[qwen3-reranker-0.6b-q8_0.gguf](https://huggingface.co/ggml-org/Qwen3-Reranker-0.6B-Q8_0-GGUF) vào
`~/Dev/services/llama-cpp/models`. Để chỗ khác thì chạy `make rerank LLAMA_DIR=...`.

### 2. Cài và chạy

```bash
make setup   # lần đầu: tạo .env với khóa mới, cài gói, tạo database
make dev     # API :8100, worker, giao diện :3100, reranker :8110; Ctrl+C để tắt
```

Mở http://localhost:3100. Sửa mã là thấy ngay; đổi `.env` thì tắt rồi chạy lại.

Không dùng reranker thì đặt `KH_RERANK_URL=` (bỏ trống) trong `.env` rồi chạy `make -j3 api worker web`.

| Lệnh | Việc |
|---|---|
| `make api`, `make worker`, `make web`, `make rerank` | Chạy riêng từng phần |
| `make migrate` | Cập nhật database |
| `make reindex` | Tính lại vector sau khi đổi mô hình embedding |
| `make minio` | Chuyển file sang MinIO |
| `make test` | pytest, ruff, kiểm tra kiểu TypeScript |

## Chạy bằng Docker

> Phần đóng gói Docker **chưa được chạy thử trọn vẹn** và chưa kèm reranker.

```bash
make up      # http://localhost:3100
make down
```

## Đăng nhập

Đăng nhập bằng email và mật khẩu do quản trị viên tạo ở trang Tài khoản. Lần đầu cài đặt, chủ sở hữu vào bằng
"Đăng nhập bằng mã gửi qua email", rồi mở menu tên mình ở góc trên bên phải và chọn "Đổi mật khẩu".

Mặc định email **không được gửi đi**: mã đăng nhập hiện ngay trên màn hình.

> **Chỉ dùng chế độ này trên máy của bạn.** Ai truy cập được API đều đăng nhập được bằng email chưa đặt mật khẩu.
> Trước khi cho người khác dùng, đặt `KH_EMAIL_ADAPTER=smtp` cùng `KH_SMTP_USERNAME`, `KH_SMTP_PASSWORD`,
> hoặc cấu hình `KH_GOOGLE_CLIENT_ID`.

## Cấu hình

Mọi cấu hình nằm trong `.env`, xem [.env.example](.env.example).

- **Dùng mô hình bên ngoài:** đổi `KH_LLM_BASE_URL`, `KH_LLM_API_KEY`, `KH_LLM_MODEL` (API kiểu OpenAI, ví dụ
  Gemini). Khi đó nội dung tài liệu được gửi tới nhà cung cấp. Embedding vẫn nên để tại máy
  (`KH_EMBEDDING_BASE_URL=http://127.0.0.1:11434/v1`).
- **Lưu file bằng MinIO:** thêm `KH_MINIO_ACCESS_KEY`, `KH_MINIO_SECRET_KEY`, chạy `make minio`, khởi động lại
  API và worker. Mặc định file nằm ở `.local/files`.

## Cấu trúc

```text
apps/api   FastAPI: mỗi module gồm routers → services → repositories → models, kèm worker xử lý tài liệu
apps/web   Giao diện Next.js
infra      Dockerfile, Modelfile, script cài đặt
tests      Kiểm thử API và kiểm tra ranh giới giữa các tầng
docs       Tài liệu phân tích và thiết kế
```

Thiết kế ban đầu: [phân tích](docs/01-phan-tich.md), [kiến trúc](docs/02-kien-truc.md),
[dữ liệu và API](docs/03-du-lieu-va-api.md); một số chỗ đã thay đổi so với mã hiện tại.
Khi API đang chạy, tài liệu API tự sinh ở http://localhost:8100/docs.

## Giới hạn hiện tại

- Đăng nhập Google, gửi email SMTP, lưu MinIO và bản đóng gói Docker đã viết mã nhưng chưa được chạy thử.
- Đưa ra mạng cần thêm HTTPS, reverse proxy giới hạn kích thước request và sao lưu.
- Câu hỏi gõ không dấu bỏ qua bước xếp hạng lại.
- OCR có thể nhận sai chữ mờ, nghiêng, viết tay hoặc bị dấu đè; tối đa 100 trang quét mỗi tệp.
- Trang tìm kiếm chỉ hiện 20 đoạn liên quan nhất.
- Các trang trong kho tri thức do mô hình nhỏ nhận tên nên có thể sót; câu tóm lược do AI viết cần đối chiếu với đoạn trích.

## Giấy phép

[PolyForm Noncommercial 1.0.0](LICENSE). Bạn được xem, chạy, sửa và chia sẻ mã nguồn cho mục đích phi thương mại.
Dùng cho mục đích thương mại cần được tác giả đồng ý.

Các mô hình AI và thư viện đi kèm theo giấy phép riêng của chúng.
