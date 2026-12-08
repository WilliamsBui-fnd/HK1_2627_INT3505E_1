#!/usr/bin/env python3
"""Small, sequential live Trello demo. Requires only Python's standard library."""

import argparse
from datetime import datetime, timezone
from getpass import getpass
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parent
SESSION = ROOT / ".local" / "session.json"
BASE = "https://api.trello.com/1"
DEMO_NAME = "SOA - API Design Patterns"
DEMO_DESC = "Board thu cho bai tap SOA tuan 11-12."
COMMANDS = ("setup", "overview", "fields", "relations", "batch", "partial-update",
            "pagination", "restore", "forget")


class DemoError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    # Do not forward credentials to a redirected host.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def dump(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def check(condition, message):
    if not condition:
        raise DemoError(message)
    print("PASS:", message)


def board_ref(value):
    value = value.strip()
    if value.startswith("https://"):
        parsed = urlparse(value)
        parts = parsed.path.strip("/").split("/")
        if parsed.hostname != "trello.com" or len(parts) < 2 or parts[0] != "b":
            raise DemoError("Chi nhan URL https://trello.com/b/<shortLink>/... hoac board ID.")
        value = parts[1]
    if not re.fullmatch(r"(?:[a-fA-F0-9]{24}|[a-zA-Z0-9]{8})", value):
        raise DemoError("Board ID/shortLink khong hop le. Hay copy URL cua board thu.")
    return value


def save_session(config):
    SESSION.parent.mkdir(mode=0o700, exist_ok=True)
    SESSION.parent.chmod(0o700)
    temporary = SESSION.with_suffix(".tmp")
    fd = os.open(str(temporary), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(config, stream)
        temporary.replace(SESSION)
    finally:
        if temporary.exists():
            temporary.unlink()


def load_session():
    if not SESSION.exists():
        raise DemoError("Chua setup. Chay: python3 demo_trello.py setup")
    config = json.loads(SESSION.read_text(encoding="utf-8"))
    if not all(config.get(key) for key in ("key", "token", "board_id", "original_name")):
        raise DemoError("Session khong day du; khong the tiep tuc.")
    return config


def api(config, method, path, params=None, body=None):
    if not path.startswith("/") or path.startswith("//"):
        raise DemoError("Endpoint khong hop le.")
    query = ("?" + urlencode(params)) if params else ""
    print(method, "/1" + path + query)
    print('Authorization: OAuth oauth_consumer_key="<hidden>", oauth_token="<hidden>"')
    headers = {
        "Authorization": 'OAuth oauth_consumer_key="{}", oauth_token="{}"'.format(
            quote(config["key"], safe=""), quote(config["token"], safe="")),
        "Accept": "application/json",
        "User-Agent": "SOA-week11-12-demo/1.0",
    }
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        print("Request body:", json.dumps(body, ensure_ascii=False))
        data = json.dumps(body).encode("utf-8")
    request = Request(BASE + path + query, data=data, headers=headers, method=method)
    try:
        with build_opener(NoRedirect).open(request, timeout=15) as response:
            raw = response.read()
            print("HTTP", response.status)
    except HTTPError as error:
        # Only expose recognized authentication error labels, never arbitrary
        # upstream bodies that might echo a credential.
        hints = {
            400: "Kiem tra tham so va quyen cua token.",
            401: "Xac thuc bi tu choi. Kiem tra API key va user token cua cung app.",
            403: "Token khong du quyen doc/ghi board nay.",
            404: "Board khong ton tai hoac token khong xem duoc board.",
            429: "Vuot rate limit. Doi roi thu lai thu cong.",
        }
        if error.code == 401:
            try:
                label = error.read(2048).decode("utf-8", errors="replace").strip().lower()
            except OSError:
                label = ""
            known_errors = {
                "invalid key": "Trello: invalid key. Lay API key tu tab Trello Auth, khong dung Client ID.",
                "invalid token": "Trello: invalid token. Dung user token hien sau Allow, khong dung Secret.",
            }
            hints[401] = known_errors.get(label, hints[401])
        raise DemoError("HTTP {}. {} Khong tu retry.".format(
            error.code, hints.get(error.code, "Request that bai."))) from None
    except (URLError, TimeoutError, OSError):
        raise DemoError("Loi mang/timeout. Khong tu retry; lenh PUT co the da duoc ap dung.") from None
    try:
        return json.loads(raw), len(raw)
    except (ValueError, UnicodeError):
        raise DemoError("Response khong phai JSON; khong ghi nhan ket qua thanh cong.") from None


def board(config, fields="name,desc,closed,url"):
    result, _ = api(config, "GET", "/boards/" + config["board_id"], {"fields": fields})
    if not isinstance(result, dict) or "id" not in result:
        raise DemoError("Response board khong dung dinh dang.")
    return result


def setup():
    if SESSION.exists():
        raise DemoError("Da co session. Dung overview; sau demo dung restore roi forget.")
    print("Nhap API key/token tai may cua ban; ky tu se KHONG hien len man hinh.")
    print("API key: lay tu Trello Auth. User token: gia tri hien sau Allow (khong phai Secret/Client ID).")
    config = {"key": getpass("API key (hidden): ").strip(),
              "token": getpass("Token read,write (hidden): ").strip()}
    if not config["key"] or not config["token"]:
        raise DemoError("Khong duoc de trong key/token.")
    config["board_id"] = board_ref(input("URL hoac ID board thu: "))
    result = board(config)
    check(result.get("name") == DEMO_NAME, "Dung board thu: " + DEMO_NAME)
    check(result.get("desc") == DEMO_DESC, "Mo ta board trung voi du lieu demo")
    check(result.get("closed") is False, "Board dang mo")
    config.update(board_id=result["id"], original_name=result["name"],
                  demo_name=result["name"] + " [PUT demo]", rename_pending=False)
    save_session(config)
    dump(result)
    print("Session luu trong .local/ (gitignored, quyen file 600).")
    print("San sang. Tiep theo: python3 demo_trello.py overview")


def overview(config):
    result = board(config)
    dump(result)
    check(result["id"] == config["board_id"], "Doc dung board bang GET va header xac thuc")


def fields(config):
    path = "/boards/" + config["board_id"]
    full, full_bytes = api(config, "GET", path, {"fields": "all"})
    print("Response fields=all:", len(full), "fields;", full_bytes, "bytes")
    small, small_bytes = api(config, "GET", path, {"fields": "name,url"})
    dump(small)
    print("Response fields=name,url:", len(small), "fields;", small_bytes, "bytes")
    check(small.get("id") == config["board_id"] and "name" in small and "url" in small,
          "Field mask tra name,url va ID cua board")
    print("Giam payload quan sat:", full_bytes - small_bytes, "bytes")
    print("Hai GET lien tiep; khong phai benchmark latency/throughput.")


def relations(config):
    lists, _ = api(config, "GET", "/boards/" + config["board_id"] + "/lists",
                   {"filter": "open", "fields": "name,closed,idBoard"})
    dump(lists)
    check(bool(lists) and all(item.get("idBoard") == config["board_id"] for item in lists),
          "List tham chieu dung board qua idBoard")
    check(all(item.get("closed") is False for item in lists), "Filter open chi tra list dang mo")


def batch(config):
    bid = config["board_id"]
    # Encode each child query first: commas inside fields must not become
    # separators in the outer comma-separated `urls` parameter.
    paths = ["/boards/" + bid + "?" + urlencode({"fields": "name,url"}),
             "/boards/" + bid + "/lists?" + urlencode({"filter": "open", "fields": "name,closed"})]
    print("Gom 2 truy van GET trong 1 HTTP request:")
    for path in paths:
        print(" ", path)
    result, _ = api(config, "GET", "/batch", {"urls": ",".join(paths)})
    check(isinstance(result, list) and len(result) == 2,
          "Nhan 2 ket qua con trong 1 response batch")
    for index, child in enumerate(result, 1):
        print("Child", index, json.dumps(child, ensure_ascii=False))
    check(all(isinstance(item, dict) and "200" in item for item in result),
          "Ca 2 truy van con tra HTTP 200")
    print("Batch nay chi gom GET, khong chung minh transaction ghi atomic.")


def partial_update(config):
    before = board(config, "name,desc,closed")
    check(before.get("name") == config["original_name"], "Ten board truoc demo dung ban goc")
    # Persist the recovery checkpoint before the remote mutation, including timeout cases.
    config["rename_pending"] = True
    save_session(config)
    result, _ = api(config, "PUT", "/boards/" + config["board_id"],
                    body={"name": config["demo_name"]})
    after = board(config, "name,desc,closed")
    print("Before:")
    dump({key: before.get(key) for key in ("name", "desc", "closed")})
    print("After:")
    dump({key: after.get(key) for key in ("name", "desc", "closed")})
    check(result.get("name") == config["demo_name"] and after.get("name") == config["demo_name"],
          "PUT chi gui name da doi ten board")
    check(after.get("desc") == before.get("desc") and after.get("closed") == before.get("closed"),
          "desc va closed khong gui van duoc giu nguyen")
    print("Nhan xet: cap nhat mot phan bang PUT; de xuat PATCH cho API moi.")
    print("Khoi phuc sau khi chup: python3 demo_trello.py restore")


def pagination(config):
    path = "/boards/" + config["board_id"] + "/actions"
    params = {"filter": "all", "limit": 2, "fields": "type,date", "memberCreator": "false"}
    first, _ = api(config, "GET", path, params)
    if not isinstance(first, list) or len(first) < 2:
        raise DemoError("Can them lich su: tao 3 list, 3 card tren board thu roi chay lai.")
    print("Page 1 (id, type, date):")
    for action in first:
        print(json.dumps({key: action.get(key) for key in ("id", "type", "date")}, ensure_ascii=False))
    cursor = first[-1]["id"]
    second, _ = api(config, "GET", path, dict(params, before=cursor))
    check(isinstance(second, list) and bool(second), "Trang 2 co du lieu cu hon")
    print("Page 2 (before=" + cursor + "; id, type, date):")
    for action in second:
        print(json.dumps({key: action.get(key) for key in ("id", "type", "date")}, ensure_ascii=False))
    check(not ({item["id"] for item in first} & {item["id"] for item in second}),
          "Hai trang khong trung action ID trong lan quan sat nay")
    print("before dung action ID lam moc; khong dung offset/page.")


def restore(config):
    current = board(config, "name")
    if current.get("name") == config["original_name"]:
        print("Ten board da la ten goc.")
    elif current.get("name") == config["demo_name"]:
        api(config, "PUT", "/boards/" + config["board_id"], body={"name": config["original_name"]})
    else:
        raise DemoError("Ten board da duoc sua ngoai demo. Khong tu ghi de; hay kiem tra tren Trello.")
    after = board(config, "name")
    check(after.get("name") == config["original_name"], "Da khoi phuc ten board goc")
    config["rename_pending"] = False
    save_session(config)


def forget(config):
    if config.get("rename_pending"):
        raise DemoError("Hay chay restore truoc khi xoa session de giu checkpoint khoi phuc.")
    SESSION.unlink()
    print("Da xoa session/key/token tren may. Thu hoi token tren Trello sau khi demo xong.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=COMMANDS)
    args = parser.parse_args()
    print("SOA - Bui Dinh Canh - 24021392 - Trello LIVE API")
    print("Step:", args.step, "| UTC:", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    try:
        if args.step == "setup":
            setup()
        else:
            globals()[args.step.replace("-", "_")](load_session())
    except (DemoError, ValueError, KeyError, TypeError, OSError) as error:
        # Internal failures must not become successful-looking screenshots.
        if isinstance(error, DemoError):
            print("STOP:", error, file=sys.stderr)
        else:
            print("STOP: Loi du lieu/session. Kiem tra cau hinh; khong ghi nhan PASS.", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nDa dung. Neu da chay partial-update, chay restore khi mang on dinh.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
