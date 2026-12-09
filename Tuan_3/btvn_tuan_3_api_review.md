# Báo cáo: Review GitHub REST API theo 9 Tiêu chí & Đề xuất Cải thiện

**Dự án / API được chọn:** GitHub REST API v3  
**Môn học:** Kiến trúc Hướng Dịch vụ (SOA)  
**Ngày thực hiện:** 06/10/2026  

---

## 1. Đánh giá Chi tiết theo 9 Tiêu chí Thiết kế RESTful API

### 1.1. Tài nguyên là danh từ (Đạt)
- Các URI đều sử dụng danh từ số nhiều đại diện cho tập hợp tài nguyên, ví dụ: `/users`, `/repos`, `/issues`, `/pulls`.
- Không sử dụng động từ trong đường dẫn URL (ví dụ: không dùng `/getUsers` hay `/createIssue`).

### 1.2. Naming nhất quán (Đạt)
- Đặt tên danh từ và tham số thống nhất bằng chữ thường (lowercase).
- Các query parameters phân tách bằng `snake_case` nhất quán (`per_page`, `sort`, `direction`, `since`).

### 1.3. Status code đúng nghĩa (Đạt)
- Phản ánh chính xác trạng thái phản hồi HTTP:
  - `200 OK`: Truy vấn thông tin thành công.
  - `201 Created`: Tạo mới thành công Issue / Pull Request.
  - `404 Not Found`: Tài nguyên hoặc Repository không tồn tại.
  - `403 Forbidden`: Vượt quá Rate Limit hoặc không đủ quyền truy cập (Scope).

### 1.4. Idempotency rõ ràng (Không đạt / Cần cải thiện)
- Mặc dù tài liệu API rất chi tiết, các lệnh `POST` tạo tài nguyên mới không hỗ trợ header `Idempotency-Key` (như chuẩn thiết kế của Stripe API), dẫn đến rủi ro trùng lặp dữ liệu khi client retry do ngắt kết nối mạng.

### 1.5. Error response có cấu trúc (Không đạt / Cần cải thiện)
- GitHub sử dụng cấu trúc lỗi tùy biến riêng (`{"message": "Not Found", "documentation_url": "..."}`).
- Chưa tuân thủ chuẩn hóa quốc tế **RFC 7807** (`application/problem+json`).

### 1.6. Pagination rõ ràng (Đạt)
- Cung cấp Header `Link` tiêu chuẩn để hỗ trợ duyệt trang (`rel="next"`, `rel="last"`, `rel="first"`, `rel="prev"`).
- Hỗ trợ tham số phân trang chuẩn: `page` và `per_page`.

### 1.7. Filter & Sort đa dạng (Đạt)
- Cho phép lọc và sắp xếp dữ liệu linh hoạt qua Query String: `?sort=created&direction=asc`, `?state=open`, `?labels=bug`.

### 1.8. Authentication & Security (Đạt)
- Bắt buộc xác thực qua Header `Authorization: Bearer <token>`.
- Hiển thị công khai và minh bạch mức giới hạn truy cập qua các header: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.

### 1.9. Versioning & Deprecation (Đạt)
- Quản lý phiên bản linh hoạt thông qua Header `Accept: application/vnd.github.v3+json` hoặc cố định qua `X-GitHub-Api-Version`.

---

## 2. Chi tiết 2 Vấn đề Phát hiện & Đề xuất Cách Sửa

### Vấn đề 1: Thiếu cơ chế Idempotency cho các HTTP POST Request
- **Mô tả hiện trạng:** Khi Client gửi lệnh `POST /repos/{owner}/{repo}/issues` để tạo Issue nhưng gặp sự cố **Network Timeout**, Client không xác định được request đã đến Server hay chưa. Nếu Client tự động **Retry**, GitHub Server sẽ tạo ra 2 Issue trùng lặp hoàn toàn.
- **Đề xuất cách sửa:**
  1. Cho phép Client truyền Header `Idempotency-Key: <UUID>` trong mỗi request `POST`.
  2. Tại lớp API Gateway / Backend Middleware, triển khai lưu trữ `Idempotency-Key` vào Redis Cache kèm TTL (ví dụ 24 giờ).
  3. **Workflow xử lý:**
     - Nếu Key chưa tồn tại trong Redis: Cho phép tiến hành tạo tài nguyên và lưu trữ kết quả response vào Redis.
     - Nếu Key đã tồn tại: Trả về ngay lập tức kết quả HTTP Status `201 Created` đã lưu từ Redis mà không thực thi lại logic tạo tài nguyên.

### Vấn đề 2: Cấu trúc Error Response chưa chuẩn hóa theo RFC 7807
- **Mô tả hiện trạng:** Phản hồi lỗi hiện tại của GitHub sử dụng định dạng riêng:
  ```json
  {
    "message": "Not Found",
    "documentation_url": "https://docs.github.com/rest"
  }
  ```
  Điều này khiến các API Client, Gateway hoặc công cụ giám sát (Monitoring Tools) tự động trong hệ thống SOA khó phân tích lỗi thống nhất.
- **Đề xuất cách sửa:**
  1. Thay đổi Response Header thành `Content-Type: application/problem+json`.
  2. Chuẩn hóa Payload báo lỗi theo tiêu chuẩn **RFC 7807 (Problem Details for HTTP APIs)**:
  ```json
  {
    "type": "https://api.github.com/errors/not-found",
    "title": "Resource Not Found",
    "status": 404,
    "detail": "The repository 'octocat/hello-world' does not exist or you do not have permission to view it.",
    "instance": "/repos/octocat/hello-world"
  }
  ```

---

## 3. Kết luận

Việc đánh giá GitHub REST API v3 cho thấy hệ thống tuân thủ rất tốt các quy chuẩn RESTful nền tảng (7/9 tiêu chí đạt). Việc nâng cấp cơ chế **Idempotency** và chuẩn hóa **Error Response theo RFC 7807** sẽ giúp nâng cao tính tin cậy và khả năng tích hợp trong kiến trúc Hướng Dịch vụ (SOA).
