Báo cáo Bài tập SOA - INT3505E_1
Họ và tên: Bùi Đình Cảnh  
Mã SV: 24021392  

---

Tuần 1: Giới thiệu API và Web Services
Bài tập: Xây dựng RESTful CRUD cơ bản cho resource books bằng Flask.

Lệnh khởi chạy Server:
```bash
# Di chuyển vào thư mục và chạy
cd Tuan_1
python3 bai6_books_crud.py
```

Lệnh Test (Chạy ở Terminal khác):
```bash
# 1. Lấy danh sách sách
curl -i http://127.0.0.1:5000/books

# Lệnh Test: Kết quả mong đợi
HTTP/1.1 200 OK
[
  {"author": "Robert C. Martin", "id": 1, "title": "Clean Code", "year": 2008},
  {"author": "Martin Kleppmann", "id": 2, "title": "Designing Data-Intensive Applications", "year": 2017}
]
```

---

Tuần 2: Kiến trúc REST và HTTP Fundamentals
Bài tập: Refactor API orders dùng SQLite, xử lý Lỗi (Error Handler) và ETag.

Lệnh khởi chạy Server:
```bash
cd Tuan_2
python3 btvn_tuan_2_app.py
```

Lệnh Test:
```bash
# 1. Lấy Order 1 kèm ETag
curl -i http://127.0.0.1:5000/orders/1

# Lệnh Test: Kết quả mong đợi
HTTP/1.1 200 OK
ETag: "d41d8cd98f00b204e9800998ecf8427e"
{"id": 1, "item": "Laptop", "quantity": 1}

# 2. Test Error Handler chuẩn RFC 7807
curl -i http://127.0.0.1:5000/orders/999

# Lệnh Test: Kết quả mong đợi
HTTP/1.1 404 NOT FOUND
Content-Type: application/problem+json
{
  "detail": "Order ID 999 not found in the database.",
  "instance": "/orders/999",
  "status": 404,
  "title": "Order Not Found",
  "type": "https://api.example.com/probs/order-not-found"
}
```

---

Tuần 3: Lab 1 - Thiết kế Resource cho Blog API
Bài tập: Xây dựng cấu trúc RESTful API cho nền tảng Blog đơn giản.

Xác định và phân loại các resource:
- users (Collection)
- users/{id} (Item)
- users/{id}/followers (Sub-resource)
- users/{id}/following (Sub-resource)
- posts (Collection)
- posts/{id} (Item)
- posts/{id}/comments (Sub-resource)
- tags (Collection)
- tags/{id} (Item)

Danh sách các API sẽ có (Thiết kế Endpoint):
- GET /api/v1/users - Danh sách người dùng
- GET /api/v1/users/{id}/followers - Danh sách người theo dõi user này
- GET /api/v1/posts - Lấy danh sách bài viết
- POST /api/v1/posts - Tạo bài viết mới
- GET /api/v1/posts/{id}/comments - Lấy danh sách bình luận của 1 bài viết

Lệnh khởi chạy Server:
```bash
cd Tuan_3
python3 lab1_blog_api.py
```

Lệnh Test:
```bash
# Lấy danh sách bài viết (Kết quả mock)
curl -i http://127.0.0.1:5000/api/v1/posts

HTTP/1.1 200 OK
[]

# Tạo bài viết mới
curl -i -X POST http://127.0.0.1:5000/api/v1/posts \
     -H "Content-Type: application/json" \
     -d '{"title": "Học REST", "content": "Rất hay", "author_id": 42}'

HTTP/1.1 201 CREATED
Location: /api/v1/posts/1
{
  "id": 1,
  "title": "Học REST",
  "content": "Rất hay",
  "author_id": 42
}
```

---

Tuần 6: Authentication và Authorization

Bài làm gồm 4 lab Basic Auth, API Key, JWT, RBAC và bài tập OpenAPI social-network cuối slide.

Hướng dẫn cài đặt, chạy và kiểm tra: [Tuan_6/README.md](Tuan_6/README.md).

Đặc tả API: [Tuan_6/openapi.yaml](Tuan_6/openapi.yaml).

Security audit: [Tuan_6/SecurityAudit.md](Tuan_6/SecurityAudit.md).

---

Tuần 7: Backend Service - Product API CRUD, Order/OrderItem, migrations, Docker Compose, health checks và pytest.

Hướng dẫn chạy và kiểm tra: [Tuan_7/README.md](Tuan_7/README.md).

---

Tuần 10: Service Operation - CI/CD, JWT và rate limit, Prometheus metrics, Grafana dashboard và alert.

Hướng dẫn chạy và kết quả kiểm tra: [Tuan_10/README.md](Tuan_10/README.md).

---

Tuần 11-12: API Design Patterns - Phân tích Trello REST API, các pattern được sử dụng, anti-pattern và demo API thật.

Bài phân tích và nguồn tham khảo: [Tuan_11_12/README.md](Tuan_11_12/README.md).

Hướng dẫn demo và chụp ảnh từng bước: [Tuan_11_12/DEMO.md](Tuan_11_12/DEMO.md).
