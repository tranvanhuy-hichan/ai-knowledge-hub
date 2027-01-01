# Phân tích hệ thống

Nguồn: bản mẫu giao diện KnowledgeHub (một file `index.html`, dữ liệu trên `localStorage`, AI mô phỏng).
Mục tiêu: hệ thống chạy thật với giao diện React và backend FastAPI, tổ chức mã theo MeetMind.

## 1. Bài toán

Một tổ chức (doanh nghiệp, cơ quan nhà nước, đơn vị sự nghiệp) cần gom tài liệu vào các kho, tìm lại được, và hỏi đáp bằng AI có dẫn nguồn.
Câu trả lời chỉ được dựa trên tài liệu mà người hỏi có quyền xem.

## 2. Vai trò và quyền

Hai lớp quyền: vai trò trong tổ chức và vai trò trong kho.

| Việc | Chủ / Quản trị tổ chức | Quản lý kho | Biên tập | Người xem |
|---|---|---|---|---|
| Mời thành viên, đổi vai trò tổ chức | Có | | | |
| Tạo kho | Có | Mọi thành viên đều tạo được | | |
| Sửa, xóa kho, chia sẻ kho | Có | Có | | |
| Tải lên, sửa, xóa tài liệu | Có | Có | Có | |
| Xem, tải xuống, tìm, hỏi AI | Có | Có | Có | Có |

Kho có hai chế độ: `organization` (mọi thành viên tổ chức là Người xem) và `private` (chỉ người được thêm).
Người tạo kho là Quản lý kho.

## 3. 18 phân hệ của bản mẫu

| Phân hệ | Giai đoạn | Backend cần |
|---|---|---|
| Kho tri thức | 1 | `knowledge_base` |
| Tài liệu | 1 | `document`, `ingestion` |
| Trợ lý AI | 1 | `chat`, `search` |
| Tổng quan | 1 | `dashboard` (chỉ đọc) |
| Cài đặt & quản trị | 1 (thành viên, quyền) | `auth`, `organization` |
| Ghi chú | 2 | `note` |
| Dự án | 2 | `project` |
| Nghiên cứu chuyên sâu | 3 | tác vụ dài dùng lại `search` và `chat` |
| AI Studio | 3 | mẫu prompt sinh sản phẩm từ kho |
| AI Agents | 3 | `agent`: hướng dẫn + phạm vi kho |
| Bản đồ tri thức | 3 | trích thực thể, quan hệ |
| Tự động hóa | Sau | bộ chạy quy trình |
| Trung tâm dữ liệu, Đào tạo nội bộ, Cổng tri thức, Kết nối, Quản lý mô hình, Developer | Sau | chưa thiết kế |

Giai đoạn 3 và "Sau" cần chốt lại yêu cầu khi giai đoạn 1 đã có người dùng. Bản mẫu chỉ có tên ô chức năng nên chưa đủ để thiết kế.

## 4. Chức năng giai đoạn 1

### Tài khoản và tổ chức
- Đăng nhập bằng Google hoặc mã gửi email, phiên bằng JWT.
- Tạo tổ chức, mời bằng email, đổi vai trò, gỡ thành viên.

### Kho tri thức
- Tạo, sửa, xóa, liệt kê có phân trang và lọc theo tên.
- Chia sẻ cho thành viên theo vai trò.
- Số tài liệu được tính từ bảng tài liệu, không lưu riêng.

### Tài liệu
- Tải lên PDF, DOCX, XLSX, PPTX, TXT, MD, tối đa 50 MB mỗi tệp.
- Trạng thái xử lý: `queued`, `processing`, `ready`, `failed` (kèm lý do, cho chạy lại).
- Xem chi tiết, tải xuống, đổi tên, chuyển kho, xóa.

### Tìm kiếm
- Tìm theo từ khóa (không phân biệt dấu) và theo ngữ nghĩa, gộp kết quả.
- Kết quả kèm đoạn trích và số trang.

### Hỏi đáp
- Hội thoại được lưu, chọn phạm vi kho.
- Trả lời hiện dần, mỗi ý dẫn về tài liệu và trang.
- Không tìm thấy căn cứ thì nói là không tìm thấy.

## 5. Yêu cầu phi chức năng

| Mặt | Yêu cầu |
|---|---|
| Bảo mật | Kiểm tra quyền ở server cho từng bản ghi; lọc quyền ngay trong câu truy vấn tìm kiếm; không trả đường dẫn lưu trữ trực tiếp |
| Riêng tư | Mặc định dùng mô hình chạy tại máy (Ollama). Chuyển sang Gemini nghĩa là nội dung tài liệu được gửi ra ngoài, phải do quản trị bật |
| An toàn AI | Nội dung tài liệu là dữ liệu, không phải lệnh; mô hình không được gọi công cụ nào ở giai đoạn 1 |
| Hiệu năng | Danh sách phân trang ở server; xử lý tài liệu chạy nền, không chặn request |
| Truy vết | Ghi nhật ký thao tác xóa, chia sẻ, đổi quyền |

## 6. Giả định cần xác nhận

1. Giao diện dùng Next.js 14 (React) như MeetMind, không dùng Vite.
2. Một máy chủ, quy mô một đơn vị: vài trăm người, vài chục nghìn trang.
3. Tài liệu chủ yếu là tiếng Việt, có lớp chữ. OCR cho bản quét để giai đoạn 2.
4. Một người có thể thuộc nhiều tổ chức.
