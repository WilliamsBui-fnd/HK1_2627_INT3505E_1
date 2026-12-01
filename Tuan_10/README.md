# Tuần 10 - Service Operation

Bùi Đình Cảnh - 24021392

## Bài đã làm

| Slide | Bài làm |
| --- | --- |
| Thực hành 4.1, BTVN 1 | `Dockerfile` multi-stage, `.github/workflows/week10.yml` test -> image GHCR tag bằng SHA -> deploy SSH; `deploy.sh` kiểm tra readiness và rollback |
| Thực hành 5.4, BTVN 2 | `app.py`: secrets từ env, Talisman, Flask-Limiter/Redis, JWT, validate input, CRUD và kiểm tra chủ sở hữu; `run_curl_proof.sh` |
| Thực hành 6.2, BTVN 3 | `prometheus-flask-exporter`, `prometheus.yml`, 4 panel Grafana trong `grafana/dashboard.json`, 1 alert trong `rules/alert.yml` |
| Thực hành tổng hợp | Compose gồm API, PostgreSQL, Redis, Prometheus, Grafana, Caddy/TLS; `/livez`, `/readyz`, backup, JSON log và SLO bên dưới |

API lấy cấu trúc JWT, CRUD orders và ownership từ bài Buổi 6 (`Tuan_6/lab4_rbac.py`, `tokens.py`). Bản Buổi 10 chuyển lưu trữ sang SQLAlchemy/PostgreSQL để chạy với Compose, giữ endpoint đơn giản: `POST /auth/login`, `GET/POST /api/orders`, `GET/PATCH /api/orders/{id}`.

## Chạy và kiểm tra trên máy

```sh
cd Tuan_10
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
sh run_curl_proof.sh | tee curl-proof.txt
```

`run_curl_proof.sh` dùng SQLite tạm, tài khoản thử và cổng 5011; nó dọn dữ liệu và dừng server khi hoàn tất. File `curl-proof.txt` ghi trạng thái HTTP thực tế cho JWT, validation, headers, rate limit và metrics. Secret thử chỉ dùng cho localhost.

Để chụp bằng chứng lệnh chạy Bài 2 và Bài 3 trong một cửa sổ Terminal: `sh demo_screenshots.sh`. Ảnh dashboard 4 panel, trang Prometheus Targets (target `flask-api` ở trạng thái `UP`) và trang Rules (alert `ApiHighErrorRate`) chụp riêng trong trình duyệt.

## Bài 3: Prometheus và Grafana thật trên Intel Mac

Đã kiểm tra bằng Prometheus 2.55.1 và Grafana OSS 11.3.1 dạng binary, không cần Docker. Tải một lần vào `.local/` (đã gitignore):

```sh
cd Tuan_10
mkdir -p .local/downloads
curl -fL -o .local/downloads/prometheus.tar.gz https://github.com/prometheus/prometheus/releases/download/v2.55.1/prometheus-2.55.1.darwin-amd64.tar.gz
echo 'ba915f45b680566646fc824f2b9793dbcd2741c157a5a599be2cb4665b38b498  .local/downloads/prometheus.tar.gz' | shasum -a 256 -c
tar -xzf .local/downloads/prometheus.tar.gz -C .local
curl -fL -o .local/downloads/grafana.tar.gz https://dl.grafana.com/oss/release/grafana-11.3.1.darwin-amd64.tar.gz
echo 'c348d8d6feb9b09d4b7e1a067efc20a8588702c2da63d19aadd446133a548c0b  .local/downloads/grafana.tar.gz' | shasum -a 256 -c
tar -xzf .local/downloads/grafana.tar.gz -C .local
```

Chạy trên máy này:

```sh
sh start_local_monitoring.sh
python3 verify_local_monitoring.py
open http://127.0.0.1:3000/d/orders-red/orders-api-red
# Chụp ảnh màn hình dashboard 4 panel sau khi mở.
# Khi không cần xem nữa:
sh stop_local_monitoring.sh
```

Các dịch vụ chỉ nghe trên localhost: API cổng 5010, Prometheus 9090, Grafana 3000. Script tạo mật khẩu thử ngẫu nhiên trong `.local/local.env` và traffic nhỏ 2 request mỗi 5 giây để dashboard luôn có dữ liệu. Grafana cho phép xem dashboard không đăng nhập từ localhost. Kết quả kiểm tra thực tế lưu ở `monitoring-proof.txt`.

## Chạy stack thật trên VM Ubuntu

Máy cần Docker Engine + Compose plugin, DNS của `API_DOMAIN` trỏ về VM, và cổng 80/443 mở. Tạo `.env` từ `.env.example`, điền password/secret riêng. Dùng password PostgreSQL dạng chữ/số để URI trong Compose không cần URL-encode. `JWT_SECRET` tạo bằng `python3 -c 'import secrets; print(secrets.token_hex(32))'`. `.env`, backup và trạng thái deploy đã được gitignore.

```sh
cd /opt/soa-week10
cp .env.example .env
# sửa .env trên VM
docker compose --env-file .env up -d --build
curl -i https://$API_DOMAIN/healthz
curl -i https://$API_DOMAIN/readyz
sh backup_db.sh
```

`/metrics` chỉ truy cập nội bộ qua mạng Compose; Caddy từ chối truy cập công khai. Prometheus scrape `api:8000/metrics` mỗi 10 giây. Grafana chỉ bind `127.0.0.1:3000`; dùng SSH tunnel để xem: `ssh -L 3000:127.0.0.1:3000 user@vm`. Dashboard được provision sẵn trong folder SOA. Vào Grafana -> Dashboards -> SOA -> Orders API - RED -> Share -> Export -> PNG để nộp ảnh sau khi có dữ liệu. Dashboard JSON là cấu hình, chưa phải PNG được xuất từ Grafana.

Để tự động deploy từ Actions, copy thư mục này vào `/opt/soa-week10`, cấp quyền chạy `deploy.sh` và `backup_db.sh`, đăng nhập GHCR trên VM nếu image riêng tư. Thiết lập GitHub secrets `PROD_HOST`, `PROD_USER`, `SSH_KEY`; tạo environment `production` với reviewer, đặt variable `ENABLE_VM_DEPLOY=true`. Khi push `main`, workflow test rồi build/push image `ghcr.io/<owner>/<repo>:<git-sha>`; job deploy dùng SHA đó. Script sao lưu DB đang chạy, cập nhật Compose, smoke-test `/readyz`, và quay lại image trước nếu thất bại. Trước lần deploy đầu, không có bản cũ để rollback.

## SLI/SLO và cảnh báo

- SLI availability: số request HTTP không lỗi 5xx chia cho tổng request đến API trong 30 ngày, lấy từ `flask_http_request_total`. 4xx là lỗi phía client, không tính là service outage.
- SLO: ít nhất 99.9% request không lỗi 5xx trong cửa sổ 30 ngày. Error budget là 0.1% tổng request. Nếu đo theo thời gian với tháng 30 ngày thì tương đương 43.2 phút, nhưng hai cách tính không hoán đổi trực tiếp.
- SLI latency: tỉ lệ request có thời gian dưới 1 giây; mục tiêu 95% trong 30 ngày. Dashboard hiển thị p95 từ histogram.
- Alert `ApiHighErrorRate`: 5xx trên 5% trong 5 phút, tối thiểu 20 request, kéo dài thêm 5 phút. Đây là ngưỡng minh họa; cần chỉnh theo traffic thật.
- Nếu budget sắp cạn: dừng rollout, kiểm tra logs bằng `request_id`, rollback image theo SHA, viết postmortem. Log JSON ghi path/status/độ trễ, không ghi token hoặc body.

## Giới hạn kiểm chứng hiện tại

Prometheus scrape thật, dashboard Grafana 4 panel và alert rule đã được kiểm tra trên localhost. Stack Compose/VM và alert ở trạng thái firing chưa được kiểm tra; alert đang inactive vì không có lỗi 5xx. Ảnh PNG dashboard sẽ được chụp trực tiếp từ giao diện Grafana đang chạy.
