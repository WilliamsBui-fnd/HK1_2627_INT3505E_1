# Tuần 11-12 - API Design Patterns: phân tích Trello REST API

- **Họ và tên:** Bùi Đình Cảnh
- **Mã sinh viên:** 24021392
- **Ngày đối chiếu tài liệu:** 08/12/2026
- **API được chọn:** Trello REST API, base URL `https://api.trello.com/1`

## 1. Yêu cầu và phạm vi

Bài tập ở trang 40 của `SOA - B11-12 - API-Design-Patterns.pdf`: phân tích một API công khai, liệt kê các pattern được sử dụng và chỉ ra ít nhất một anti-pattern.

Bài chọn Trello vì mô hình board, list, card và member dễ liên hệ với quản lý công việc. Phạm vi khảo sát gồm phương thức HTTP, truy vấn, quan hệ, batch và webhook. “API công khai” ở đây là API có tài liệu và giao diện cho nhà phát triển sử dụng; truy cập dữ liệu riêng vẫn cần xác thực.

Các nhận định dưới đây dựa trên tài liệu chính thức được dẫn ngay tại từng mục. Script [demo_trello.py](demo_trello.py) phục vụ kiểm chứng bằng API thật trên board thử. Hướng dẫn thao tác và chụp ảnh: [DEMO.md](DEMO.md).

## 2. Các pattern được sử dụng

| Pattern trong bài học | Ví dụ của Trello, đường dẫn sau `/1` | Ý nghĩa | Nguồn |
| --- | --- | --- | --- |
| Standard methods, slide 6 | `POST /cards`, `GET /cards/{id}`, `PUT /cards/{id}`, `DELETE /cards/{id}` | Các thao tác tạo, đọc, cập nhật, xóa tập trung quanh tài nguyên card. Cách dùng PUT cần đánh giá riêng ở mục 4. | [Cards][cards] |
| Partial retrieval / field mask, slide 9 | `GET /boards/{id}?fields=name,url` | Client chọn trường cần lấy; ID vẫn có thể được trả kèm. | [API Introduction][intro] |
| Filtering, slide 16 | `GET /boards/{id}/lists?filter=open` | Chỉ lấy list đang mở thay vì tải cả tập rồi tự lọc. | [Nested Resources][nested] |
| Pagination bằng mốc, slide 15 | `GET /boards/{id}/actions?limit=2&before={actionId}` | Duyệt lịch sử theo mốc thời gian/ID thay cho dịch vị trí bằng offset. | [Paging][intro] |
| Cross references, slide 23 | List có `idBoard`; card có `idList`, `idBoard` | ID diễn đạt quan hệ mà không phải lặp toàn bộ dữ liệu tài nguyên đích. | [Lists][lists], [Cards][cards] |
| Association resources, slide 24 | `GET /boards/{id}/memberships`, `PUT /boards/{id}/memberships/{idMembership}?type=normal` | Membership biểu diễn quan hệ member-board và loại thành viên. | [Boards][boards] |
| Custom methods, slide 11 | `POST /cards/{id}/markAssociatedNotificationsRead` | Thao tác nghiệp vụ đánh dấu thông báo đã đọc, gắn với ngữ cảnh card. | [Cards][cards] |
| Batch, slide 17 | `GET /batch?urls=...` | Gom tối đa 10 truy vấn GET trong một HTTP request. | [Batch][batch] |
| Webhook, slide 28-29 | Trello POST sự kiện đến `callbackURL` đã đăng ký | Client nhận thông báo khi tài nguyên thay đổi. | [Webhooks][webhooks] |
| Retry với backoff, slide 31 | Webhook gửi lại sau 30, 60, 120 giây khi lỗi | Giãn khoảng chờ giữa các lần gửi lại. | [Webhooks - Retries][webhooks] |

### 2.1. Chọn trường và lọc là hai việc khác nhau

`fields=name,url` chọn **thuộc tính** của mỗi đối tượng, còn `filter=open` chọn **đối tượng** trong tập kết quả. Có thể kết hợp:

```http
GET /1/boards/{boardId}/lists?filter=open&fields=name,closed,idBoard
```

Trong màn hình quản lý công việc, truy vấn này đủ để hiển thị tên list và biết board sở hữu nó. Client tránh nhận các trường không dùng. Đổi lại, client phải hiểu tên trường và giá trị lọc hợp lệ. Đây là lựa chọn giảm dữ liệu truyền, chưa chứng minh server thực hiện ít truy vấn database hơn. [Nguồn tham số: Nested Resources][nested].

### 2.2. Phân trang theo mốc

Ví dụ thiết kế truy vấn, chưa phải kết quả thực nghiệm:

```http
GET /1/boards/{boardId}/actions?filter=all&limit=2
GET /1/boards/{boardId}/actions?filter=all&limit=2&before={lastActionId}
```

`before` chấp nhận mốc ngày hoặc action ID. Với trang trả về theo chiều từ mới đến cũ, client dùng ID cuối trang làm mốc cho trang tiếp theo. Đây là cách áp dụng phân trang theo mốc gần với cursor pagination trong slide; Trello không bắt buộc dùng token cursor mờ. Không suy ra rằng hai trang là một snapshot bất biến khi dữ liệu đang thay đổi. [Nguồn: Actions Nested Resource][nested].

### 2.3. Quan hệ tài nguyên và membership

Board chứa nhiều list; list chứa nhiều card. Các ID tham chiếu giúp client liên kết dữ liệu đã có trong bộ nhớ. Đường dẫn `/boards/{id}/lists` diễn đạt rõ phạm vi tập con. Membership bổ sung một cách nhìn khác: quan hệ giữa người và board có định danh, đồng thời có `type`, nên phù hợp với association resource có metadata. [Nguồn: Boards][boards].

Lợi ích là có thể xử lý quan hệ như dữ liệu riêng. Chi phí là client cần hiểu thêm khái niệm membership, kiểm soát quyền và đồng bộ khi thông tin quan hệ thay đổi.

### 2.4. Batch đọc và batch ghi nguyên tử

```http
GET /1/batch?urls={encodedUrls}
```

Danh sách URL con có thể gồm `/boards/{id}?fields=name,url` và `/boards/{id}/lists?filter=open`. Trello giới hạn batch ở tối đa 10 GET. [Nguồn: Batch][batch].

Pattern này giảm số lần đi-về HTTP khi client cần nhiều dữ liệu độc lập. Nó không đồng nghĩa transaction ghi nguyên tử như ví dụ batch delete trong slide 17. Khi dùng batch, client vẫn cần kiểm tra kết quả từng truy vấn con; không chỉ nhìn trạng thái của HTTP request ngoài.

### 2.5. Webhook và khả năng chịu lỗi

Trello gửi payload có `action` và `model`; định danh action là một dữ liệu receiver có thể dùng để chống xử lý trùng. Tài liệu mô tả ba lần retry với các khoảng chờ 30, 60, 120 giây, đồng thời hỗ trợ chữ ký `X-Trello-Webhook` dùng HMAC-SHA1 trên body nối với callback URL. [Nguồn: Webhooks][webhooks].

Đề xuất phía receiver: xác minh chữ ký trên body nguyên gốc, lưu action ID cùng cập nhật nghiệp vụ trong một transaction, rồi trả 2xx. Nếu action đã được xử lý thì xác nhận lại mà không cộng doanh thu hay gửi thông báo lần nữa. Đây là thiết kế đề xuất cho hệ thống tích hợp, không phải khẳng định Trello tự chống trùng giúp receiver. Không giả định giao sự kiện đúng một lần hoặc luôn đúng thứ tự.

## 3. Tác động hiệu năng và đánh đổi

| Lựa chọn | Lợi ích kỳ vọng | Chi phí cần tính đến |
| --- | --- | --- |
| Field mask | Ít byte JSON truyền và phân tích hơn | Kiểm tra danh sách trường; client phụ thuộc tên trường |
| Lọc + phân trang | Tập kết quả và bộ nhớ mỗi lần nhỏ hơn | Cần nhiều lần gọi và lưu mốc; không tự có snapshot nhất quán |
| Tham chiếu bằng ID | Giảm lặp dữ liệu | Có thể phát sinh thêm request nếu client chưa có tài nguyên liên quan |
| Batch đọc | Giảm số lượt HTTP phía client | Response gộp lớn hơn; phải xử lý kết quả từng phần |
| Webhook | Giảm polling khi không có thay đổi | Cần endpoint nhận, xác thực, chống trùng và lưu trạng thái |
| Retry/backoff | Có cơ hội phục hồi sau lỗi tạm thời | Tăng độ trễ, traffic và chi phí lưu sự kiện |

Đây là phân tích định tính. Demo chỉ so sánh số byte response của hai GET có/không có field mask và số request ở batch. Không dùng kết quả đó để kết luận về throughput, p95 latency hay mức giảm CPU. Trello có rate limit và có thể trả 429; client nên chờ theo hướng dẫn response nếu có, dùng backoff có giới hạn cho request an toàn và tránh retry ghi mù quáng. [Nguồn hành vi 429: Rate Limits][rate].

## 4. Anti-pattern và đề xuất cải thiện

### 4.1. Dùng PUT cho cập nhật một phần

**Bằng chứng tài liệu:** API Introduction có ví dụ `PUT /1/boards/{id}` với JSON chỉ chứa `name` để đổi tên board. [Nguồn: phần Boards][intro].

**Đối chiếu bài học:** slide 10 dùng PATCH cho thay đổi một phần; RFC 9110 mô tả PUT theo ý định tạo hoặc thay thế trạng thái tài nguyên. Dùng PUT như partial update làm client phải ghi nhớ hợp đồng riêng của Trello thay vì suy luận theo phương thức chuẩn. [Nguồn chuẩn HTTP: RFC 9110, mục 9.3.4][put].

**Kiểm chứng thực tế:** trên board thử có mô tả không rỗng, script `partial-update` gửi PUT chỉ chứa tên mới, rồi GET kiểm tra. Tên board đổi trong khi `desc` và `closed` giữ nguyên; các request đều trả HTTP 200. Ảnh Before/After nằm tại [mục 5.5](#55-put-cập-nhật-một-phần).

**Đề xuất cho thiết kế API mới:** cung cấp PATCH với một định dạng patch rõ ràng, ví dụ JSON Merge Patch:

```http
PATCH /1/boards/{boardId}
Content-Type: application/merge-patch+json

{"name":"SOA - API Design Patterns [PUT demo]"}
```

Đây là **đề xuất**, không phải endpoint PATCH đang được demo trên Trello. Nếu cải tiến API đã có người dùng, cần duy trì tương thích cho PUT cũ và công bố hành vi của phiên bản mới. Nhận định anti-pattern tập trung vào độ rõ nghĩa và tính dự đoán; không khẳng định mọi request PUT của Trello đều gây mất dữ liệu hay không idempotent.

### 4.2. Cho phép truyền token trong query URL

**Bằng chứng:** hướng dẫn Trello Auth cho phép `?key={apiKey}&token={apiToken}` và cũng hỗ trợ header `Authorization: OAuth ...`. Tài liệu phân biệt API key có thể công khai với user token phải giữ bí mật. [Nguồn: Authorization][auth]. Ảnh ví dụ query URL nằm tại [mục 5.8](#58-token-trong-query-url-theo-tài-liệu).

**Vấn đề:** URL chứa token có thể bị ghi lại trong access log, công cụ theo dõi hoặc lịch sử lệnh. HTTPS bảo vệ đường truyền nhưng không tự loại bỏ token khỏi các nơi lưu URL. OWASP khuyến nghị đưa thông tin xác thực vào header thay vì URL. [Nguồn: REST Security Cheat Sheet][owasp].

**Cải thiện áp dụng ngay trong demo:** dùng header được Trello hỗ trợ:

```http
GET /1/boards/{boardId}?fields=name,url
Authorization: OAuth oauth_consumer_key="<apiKey>", oauth_token="<apiToken>"
```

Phần phân tích không có nghĩa Trello bắt buộc truyền token qua URL. Anti-pattern là cách truyền token bằng query được tài liệu cho phép; cách dùng header là lựa chọn có sẵn. Demo không gửi token thật qua query và không in credential lên màn hình.

## 5. Demo và bằng chứng

Chuẩn bị board riêng, API key và token có quyền `read,write`, sau đó làm theo [DEMO.md](DEMO.md). Chỉ dùng thư viện chuẩn Python, không chạy server nền, không benchmark hay tạo tải.

```sh
cd /Users/khach/Documents/HOBO/SOA/Tuan_11_12
python3 demo_trello.py setup
python3 demo_trello.py overview
python3 demo_trello.py fields
python3 demo_trello.py relations
python3 demo_trello.py batch
python3 demo_trello.py partial-update
python3 demo_trello.py pagination
python3 demo_trello.py restore
python3 demo_trello.py forget
```

Mỗi lệnh là một bước riêng để dừng chụp ảnh. `setup` nhận key/token bằng nhập ẩn, lưu session trong `.local/` đã gitignore với quyền file 600. `partial-update` đổi tên board thử; checkpoint được lưu trước PUT, `restore` khôi phục tên ban đầu. `forget` xóa credential cục bộ sau khi đã khôi phục. Không có tự retry khi lỗi mạng.

**Kết quả kiểm chứng:** setup, GET board, field mask, quan hệ list-board, lọc list đang mở, batch đọc, PUT cập nhật một phần và phân trang đã được kiểm chứng với Trello thật bằng tài khoản của người thực hiện. Bằng chứng gồm **sáu ảnh API thật** có HTTP 200 và **hai ảnh tài liệu** về retry webhook, token trong query URL. Đã chạy `restore` và GET xác nhận tên board trở lại `SOA - API Design Patterns` ngày 08/12/2026. Webhook/retry được phân tích từ tài liệu, chưa chạy sender/receiver thực tế. Các pattern khác trong bảng mục 2 được nhận diện từ tài liệu dẫn nguồn; không suy ra API thiếu pattern ngoài phạm vi khảo sát.

Kiểm tra cục bộ: `python3 -m unittest -v test_demo_trello.py` chạy **10 kiểm tra, đều đạt**. Các kiểm tra dùng dữ liệu giả lập để kiểm tra credential không xuất hiện trong URL/output, chẩn đoán 401 chỉ hiển thị nhãn lỗi đã nhận diện, lỗi HTTP/mạng không tự retry, URL batch được mã hóa đúng và checkpoint có thể khôi phục sau timeout. Không gửi request tới Trello trong các kiểm tra này.

Danh sách ảnh và trạng thái tiếp nhận nằm ở [evidence/README.md](evidence/README.md).

### 5.1. GET board và xác thực qua header

Ảnh do người thực hiện chụp từ Terminal ngày 08/12/2026. Request GET trả HTTP 200 cùng ID, tên, mô tả, trạng thái và URL board thử. Header Authorization được che giá trị; URL request không chứa key/token. Dòng PASS xác nhận ID trả về khớp board đã cấu hình.

![GET board thật qua Trello API, HTTP 200 và Authorization đã che](evidence/01-get-board.png)

### 5.2. Partial retrieval bằng field mask

Hai GET đều trả HTTP 200. Trong lần quan sát này, `fields=all` trả **35 trường, 6628 byte**; `fields=name,url` trả **3 trường, 130 byte**, bao gồm ID được trả kèm. Payload giảm **6498 byte**. Kết quả minh họa giảm dữ liệu response; hai request liên tiếp không phải benchmark latency hay throughput.

![Field mask trên Trello thật: từ 6628 byte xuống 130 byte](evidence/02-field-mask.png)

### 5.3. Quan hệ tài nguyên và filtering

GET `/boards/{id}/lists?filter=open&fields=name,closed,idBoard` trả HTTP 200 với ba list: **Cần làm**, **Đang làm**, **Hoàn thành**. Cả ba có `closed: false` và `idBoard` khớp ID board thử; hai kiểm tra đều PASS. Kết quả minh họa đường dẫn tập con, tham chiếu bằng ID và các đối tượng trả về đều thỏa bộ lọc. Board thử chưa có list đóng để đối chứng việc loại bỏ list đóng.

![Ba list đang mở tham chiếu cùng board, HTTP 200 và hai kiểm tra PASS](evidence/03-relations-filter.png)

### 5.4. Batch hai truy vấn GET

Một GET `/batch` gom truy vấn thông tin board và danh sách list đang mở. HTTP request ngoài trả **200**; hai kết quả con đều có mã **200**, lần lượt chứa thông tin board và ba list. Cả hai kiểm tra PASS. Kết quả chứng minh hai truy vấn đọc được gom trong một request HTTP, chưa chứng minh mức tăng tốc hay tính nguyên tử của thao tác ghi.

![Batch Trello thật: một request HTTP, hai kết quả con đều 200](evidence/04-batch.png)

### 5.5. PUT cập nhật một phần

Chuỗi GET trước, PUT và GET sau đều trả HTTP 200. Request body của PUT chỉ có `name`. Board đổi từ `SOA - API Design Patterns` thành `SOA - API Design Patterns [PUT demo]`, trong khi mô tả `Board thu cho bai tap SOA tuan 11-12.` và `closed: false` giữ nguyên. Hai kiểm tra sau cập nhật đều PASS, cung cấp bằng chứng thực tế cho nhận định tại mục 4.1.

![PUT chỉ gửi name, Before/After giữ nguyên desc và closed trên Trello thật](evidence/05-put-partial-update.png)

### 5.6. Phân trang actions theo mốc ID

Hai GET actions đều trả HTTP 200, mỗi trang có hai action. Request thứ hai truyền `before` bằng ID cuối trang đầu (`6b17ee8a0f63ec9c6b52fae0`). Trang thứ hai có dữ liệu cũ hơn và không trùng action ID với trang đầu trong lần quan sát; các kiểm tra đều PASS. Đây là minh họa phân trang bằng mốc, không khẳng định tính nhất quán snapshot khi có cập nhật đồng thời.

![Hai trang actions trên Trello thật, dùng before theo action ID và không trùng ID](evidence/06-pagination.png)

Sau khi chụp ảnh phân trang, đã chạy `restore`: GET trước, PUT khôi phục và GET xác nhận đều trả HTTP 200; kiểm tra tên board ban đầu PASS. Các list/card vẫn được giữ lại.

### 5.7. Chính sách retry webhook trong tài liệu

Ảnh trích phần **Retries** của [tài liệu Webhooks chính thức][webhooks] nêu ba lần gửi lại với khoảng chờ lần lượt 30, 60 và 120 giây. Đây là bằng chứng tài liệu cho pattern retry/backoff; chưa thực nghiệm việc nhận webhook hoặc chờ các lần retry trên receiver.

![Tài liệu Trello mô tả ba lần retry webhook với khoảng chờ 30, 60, 120 giây](evidence/07-webhook-retries-docs.png)

### 5.8. Token trong query URL theo tài liệu

Ảnh phần **Authorization via Query Parameters** của [tài liệu Authorization][auth] cho thấy ví dụ GET dùng `key={{apiKey}}&token={{apiToken}}`. Các giá trị đều là placeholder. Ảnh hỗ trợ bằng chứng cho anti-pattern ở mục 4.2; demo thực tế sử dụng Authorization header như ảnh mục 5.1, không gửi token thật trong URL.

![Tài liệu Trello cho phép truyền key và token qua query URL, với giá trị placeholder](evidence/08-auth-query-docs.png)

## 6. Tài liệu tham khảo

- Slide môn học: `SOA - B11-12 - API-Design-Patterns.pdf`, đặc biệt trang 6, 9-17, 22-32 và 40.
- [Trello - API Introduction][intro].
- [Trello - Cards REST API][cards].
- [Trello - Lists REST API][lists].
- [Trello - Boards REST API][boards].
- [Trello - Nested Resources][nested].
- [Trello - Batch REST API][batch].
- [Trello - Webhooks][webhooks].
- [Trello - Authorization][auth].
- [Trello - Rate Limits][rate].
- [RFC 9110 - HTTP Semantics, PUT][put].
- [OWASP - REST Security Cheat Sheet][owasp].

[intro]: https://developer.atlassian.com/cloud/trello/guides/rest-api/api-introduction/
[cards]: https://developer.atlassian.com/cloud/trello/rest/api-group-cards/
[lists]: https://developer.atlassian.com/cloud/trello/rest/api-group-lists/
[boards]: https://developer.atlassian.com/cloud/trello/rest/api-group-boards/
[nested]: https://developer.atlassian.com/cloud/trello/guides/rest-api/nested-resources/
[batch]: https://developer.atlassian.com/cloud/trello/rest/api-group-batch/
[webhooks]: https://developer.atlassian.com/cloud/trello/guides/rest-api/webhooks/
[auth]: https://developer.atlassian.com/cloud/trello/guides/rest-api/authorization/
[rate]: https://developer.atlassian.com/cloud/trello/guides/rest-api/rate-limits/
[put]: https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.4
[owasp]: https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html#sensitive-information-in-http-requests
