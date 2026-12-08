# Bằng chứng tuần 11-12

Đã kiểm tra đủ **8 ảnh** do người thực hiện chụp ngày 08/12/2026: **6 ảnh API thật và 2 ảnh tài liệu Trello**. Các ảnh API thật có lệnh chạy, HTTP 200 và PASS; credential được che. Field mask giảm response từ 6628 byte xuống 130 byte; batch trả hai kết quả con đều 200; PUT chỉ đổi name; hai trang actions không trùng ID trong lần quan sát. Đã khôi phục tên board bằng script và GET xác nhận thành công. Hai ảnh tài liệu minh họa retry 30, 60, 120 giây và token trong query URL bằng placeholder.

| File ảnh | Nội dung | Loại bằng chứng | Trạng thái |
| --- | --- | --- | --- |
| [01-get-board.png](01-get-board.png) | GET board, HTTP status, Authorization đã che | API thật | Đã kiểm tra |
| [02-field-mask.png](02-field-mask.png) | Field mask, số trường và số byte response | API thật | Đã kiểm tra |
| [03-relations-filter.png](03-relations-filter.png) | List thuộc board, `idBoard`, filter open | API thật | Đã kiểm tra |
| [04-batch.png](04-batch.png) | Một request batch, hai kết quả con | API thật | Đã kiểm tra |
| [05-put-partial-update.png](05-put-partial-update.png) | PUT chỉ gửi name; mô tả và closed giữ nguyên | API thật | Đã kiểm tra |
| [06-pagination.png](06-pagination.png) | Hai trang actions, mốc before và kiểm tra ID | API thật | Đã kiểm tra |
| [07-webhook-retries-docs.png](07-webhook-retries-docs.png) | Chính sách retry webhook | Tài liệu Trello | Đã kiểm tra |
| [08-auth-query-docs.png](08-auth-query-docs.png) | Token trong query URL, dùng placeholder | Tài liệu Trello | Đã kiểm tra |

Hướng dẫn tái hiện: [DEMO.md](../DEMO.md). Toàn bộ ảnh đã được nhúng tại mục 5 của [README tuần](../README.md), kèm nhận xét đúng với kết quả quan sát. Bản gốc trên Desktop được giữ nguyên.
