# Demo Trello thật và chụp ảnh từng bước

Chạy từng bước theo hướng dẫn trong chat. Dừng sau mỗi màn hình cần chụp. Chưa commit/push trong giai đoạn chuẩn bị ảnh.

## Bước 1 - Tạo dữ liệu thử trên Trello

Đăng nhập https://trello.com bằng tài khoản của người thực hiện. Tạo board **Private** với tên chính xác:

```text
SOA - API Design Patterns
```

Điền mô tả board chính xác:

```text
Board thu cho bai tap SOA tuan 11-12.
```

Tạo ba list `To Do`, `Doing`, `Done`. Mỗi list có một card, lần lượt `Phan tich API`, `Demo field mask`, `Viet bao cao`. Nếu board có list mặc định khác thì đổi tên chúng thay vì tạo thêm. Các thao tác này tạo đủ lịch sử để demo hai trang actions. Dùng dữ liệu thử vì các bước sau sẽ in tên list, board và ID ra Terminal.

Giữ tab board mở và copy URL dạng `https://trello.com/b/<shortLink>/...`. Chưa cần chụp ảnh ở bước này.

## Bước 2 - Tạo API key và token trên máy của người thực hiện

Theo [hướng dẫn xác thực chính thức](https://developer.atlassian.com/cloud/trello/guides/rest-api/authorization/):

1. Mở https://trello.com/apps/admin (trang quản lý Power-Up cũ có thể chuyển hướng về đây).
2. Tạo Power-Up/app phục vụ bài tập, đặt tên `SOA API Patterns Demo`, chọn Workspace của mình. Các trường liên hệ điền thông tin của mình nếu giao diện yêu cầu; không cần tạo iframe để gọi REST API. Nếu giao diện khác hướng dẫn, dừng lại và mô tả màn hình trong chat.
3. Mở **Trello Auth**, chọn **Generate a new API Key** và lấy API key.
4. Mở URL sau trong trình duyệt, thay `<API_KEY>` bằng key vừa tạo:

   ```text
   https://trello.com/1/authorize?expiration=1day&scope=read,write&response_type=token&name=SOA%20API%20Patterns%20Demo&key=<API_KEY>
   ```

5. Kiểm tra đúng app/tài khoản, cấp quyền và lấy token. `read,write` dùng cho đọc dữ liệu và đổi/khôi phục tên board. Token Trello Auth có phạm vi theo quyền được cấp, không được script giới hạn ở một board; script chỉ nhắm board thử đã kiểm tra.

**Không chụp màn hình chứa token, không gửi token vào chat, không dán token vào lệnh shell.** Script sẽ hỏi bằng nhập ẩn. Không cần application secret cho các bước demo này.

## Bước 3 - Setup cục bộ

Mở Terminal:

```sh
cd /Users/khach/Documents/HOBO/SOA/Tuan_11_12
python3 demo_trello.py setup
```

Nhập lần lượt API key, token và URL board thử. Hai giá trị đầu được ẩn khi nhập; dán xong nhấn Enter dù không nhìn thấy ký tự. Script GET board, xác minh tên/mô tả và lưu `.local/session.json`. Chưa chụp lúc đang mở trang token.

Nếu setup báo sai tên/mô tả thì chỉnh board và chạy lại setup. Nếu HTTP 401/403, kiểm tra key, token và quyền; không gửi credential trong ảnh lỗi. Setup thành công không tự kiểm tra quyền ghi: bước PUT sẽ kiểm chứng quyền đó.

## Bước 4 - Chụp GET và xác thực bằng header

```sh
clear
python3 demo_trello.py overview
```

Chụp toàn bộ lệnh, `GET`, header đã che, `HTTP 200`, JSON board và dòng `PASS`. Lưu thành `evidence/01-get-board.png`.

Giải thích: GET đọc tài nguyên theo ID; credential đi qua Authorization, không nằm trong URL.

## Bước 5 - Chụp field mask

```sh
clear
python3 demo_trello.py fields
```

Chụp hai request `fields=all`, `fields=name,url`, số trường/số byte và JSON nhỏ. Lưu `evidence/02-field-mask.png`.

Giải thích: chọn ít trường giúp giảm payload quan sát được. Đây không phải phép đo tốc độ server.

## Bước 6 - Chụp quan hệ và lọc

```sh
clear
python3 demo_trello.py relations
```

Chụp URL có `filter=open`, các list có `idBoard`, `closed: false` và hai dòng PASS. Lưu `evidence/03-relations-filter.png`.

Giải thích: đường dẫn lồng biểu diễn tập list của board; `idBoard` là tham chiếu; filter chọn list đang mở.

## Bước 7 - Chụp batch

```sh
clear
python3 demo_trello.py batch
```

Chụp hai URL con, request `/1/batch`, response và các dòng PASS. Lưu `evidence/04-batch.png`. Nếu vượt chiều cao cửa sổ, giảm cỡ chữ bằng Command + dấu trừ một hoặc hai lần; ưu tiên vẫn đọc rõ chữ.

Giải thích: hai truy vấn GET được gom trong một request HTTP. Không đánh đồng với batch ghi nguyên tử.

## Bước 8 - Chụp anti-pattern PUT cập nhật một phần

```sh
clear
python3 demo_trello.py partial-update
```

Script đổi tên board sang `SOA - API Design Patterns [PUT demo]`, chỉ gửi trường `name`. Chụp PUT, request body, trạng thái HTTP, Before/After và các dòng PASS về `desc`, `closed`. Lưu `evidence/05-put-partial-update.png`.

Giải thích: API có hành vi cập nhật một phần qua PUT; đối chiếu slide 10 và đề xuất PATCH. Không chạy lại bước này ngay khi đã thành công; dùng `restore` nếu cần làm lại.

Nếu mất mạng sau PUT, checkpoint khôi phục vẫn còn. Kiểm tra tên trên Trello rồi chạy `restore` khi mạng ổn định. Script không tự gửi lại PUT.

## Bước 9 - Chụp phân trang theo mốc

```sh
clear
python3 demo_trello.py pagination
```

Chụp hai request có `limit=2`, request thứ hai có `before` bằng ID cuối trang đầu, dữ liệu hai trang và PASS không trùng ID. Lưu `evidence/06-pagination.png`.

Nếu thiếu lịch sử, tạo thêm card hoặc đổi tên một card trên board thử rồi chạy lại. Không tạo traffic lớn để minh họa pagination.

## Bước 10 - Bổ sung bằng chứng tài liệu cho webhook và token URL

Hai tính năng này được phân tích qua tài liệu, không nằm trong script gọi API:

- Mở https://developer.atlassian.com/cloud/trello/guides/rest-api/webhooks/ và tìm `Retries`. Chụp tiêu đề và các mốc 30, 60, 120 giây, có thanh địa chỉ. Lưu `evidence/07-webhook-retries-docs.png`.
- Mở https://developer.atlassian.com/cloud/trello/guides/rest-api/authorization/ và tìm `Passing Token and Key`. Chụp ví dụ query params dùng placeholder và phần Authorization header nếu vừa màn hình. Lưu `evidence/08-auth-query-docs.png`.

Không cần dựng callback URL hay chạy tunnel cho bài phân tích này. Không dùng ảnh tài liệu để khẳng định đã nhận webhook thật.

## Bước 11 - Khôi phục và kết thúc

```sh
python3 demo_trello.py restore
python3 demo_trello.py forget
```

`restore` chỉ khôi phục tên board mà demo đã đổi; giữ nguyên list/card. `forget` xóa credential khỏi file session, không thu hồi token phía Trello. Sau khi hết nhu cầu demo, vào Trello thu hồi token của app. Chưa tự xóa board thử.

## Nộp ảnh vào README

Trên Mac có thể nhấn **Command + Shift + 4** để chọn vùng cửa sổ Terminal. Đảm bảo ảnh có lệnh và kết quả, không cắt mất HTTP status hay PASS. Chuyển ảnh về thư mục `evidence/` với tên đã nêu, hoặc cung cấp đường dẫn file ảnh trong chat để được sắp xếp và nhúng vào README.

Ảnh do người thực hiện chụp từ API thật sẽ được kiểm tra trước khi gắn vào báo cáo. Không tạo ảnh kết quả giả, không dùng dữ liệu kiểm thử cục bộ làm bằng chứng Trello.
