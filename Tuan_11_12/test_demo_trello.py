"""Offline checks for credentials, failures and recovery; no calls to Trello."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlparse

import demo_trello as demo


class DemoSafetyTests(unittest.TestCase):
    def setUp(self):
        self.config = {
            "key": "private-test-key", "token": "private-test-token",
            "board_id": "abcdef0123456789abcdef01", "original_name": demo.DEMO_NAME,
            "demo_name": demo.DEMO_NAME + " [PUT demo]", "rename_pending": False,
        }

    def test_auth_is_in_header_and_not_in_output_or_url(self):
        response = Mock()
        response.status = 200
        response.read.return_value = b'{"id":"board"}'
        opener = Mock()
        opener.open.return_value.__enter__ = Mock(return_value=response)
        opener.open.return_value.__exit__ = Mock(return_value=False)
        output = io.StringIO()
        with patch.object(demo, "build_opener", return_value=opener), redirect_stdout(output):
            result, _ = demo.api(self.config, "GET", "/boards/test", {"fields": "name"})
        request = opener.open.call_args.args[0]
        self.assertIn(self.config["token"], request.get_header("Authorization"))
        for secret in (self.config["key"], self.config["token"]):
            self.assertNotIn(secret, request.full_url)
            self.assertNotIn(secret, output.getvalue())
        self.assertEqual(result["id"], "board")
        opener.open.assert_called_once()

    def test_http_error_does_not_print_server_body_or_retry(self):
        opener = Mock()
        opener.open.side_effect = HTTPError(
            demo.BASE + "/test", 429, "rate limited", {},
            io.BytesIO(self.config["token"].encode()))
        output = io.StringIO()
        with patch.object(demo, "build_opener", return_value=opener), redirect_stdout(output):
            with self.assertRaisesRegex(demo.DemoError, "HTTP 429"):
                demo.api(self.config, "GET", "/test")
        self.assertNotIn(self.config["token"], output.getvalue())
        opener.open.assert_called_once()

    def test_network_failure_does_not_retry_put(self):
        opener = Mock()
        opener.open.side_effect = URLError("timeout with private-test-token")
        output = io.StringIO()
        with patch.object(demo, "build_opener", return_value=opener), redirect_stdout(output):
            with self.assertRaises(demo.DemoError) as caught:
                demo.api(self.config, "PUT", "/boards/test", body={"name": "demo"})
        self.assertNotIn(self.config["token"], str(caught.exception))
        opener.open.assert_called_once()

    def test_auth_error_reports_only_known_labels(self):
        for label in ("invalid key", "invalid token"):
            with self.subTest(label=label):
                opener = Mock()
                opener.open.side_effect = HTTPError(
                    demo.BASE + "/test", 401, "Unauthorized", {}, io.BytesIO(label.encode()))
                with patch.object(demo, "build_opener", return_value=opener), \
                        redirect_stdout(io.StringIO()), self.assertRaisesRegex(demo.DemoError, label):
                    demo.api(self.config, "GET", "/test")
                opener.open.assert_called_once()

    def test_unknown_auth_body_cannot_leak_credentials(self):
        opener = Mock()
        opener.open.side_effect = HTTPError(
            demo.BASE + "/test", 401, "Unauthorized", {},
            io.BytesIO(("invalid token " + self.config["token"]).encode()))
        output = io.StringIO()
        with patch.object(demo, "build_opener", return_value=opener), redirect_stdout(output):
            with self.assertRaises(demo.DemoError) as caught:
                demo.api(self.config, "GET", "/test")
        self.assertNotIn(self.config["token"], output.getvalue() + str(caught.exception))

    def test_timeout_keeps_checkpoint_and_restore_recovers(self):
        with tempfile.TemporaryDirectory() as directory:
            session = Path(directory) / ".local" / "session.json"
            before = {"name": demo.DEMO_NAME, "desc": demo.DEMO_DESC, "closed": False}
            with patch.object(demo, "SESSION", session), redirect_stdout(io.StringIO()):
                with patch.object(demo, "board", return_value=before), patch.object(
                    demo, "api", side_effect=demo.DemoError("timeout")):
                    with self.assertRaises(demo.DemoError):
                        demo.partial_update(self.config)
                stored = json.loads(session.read_text())
                self.assertTrue(stored["rename_pending"])
                self.assertEqual(session.stat().st_mode & 0o777, 0o600)
                self.assertEqual(session.parent.stat().st_mode & 0o777, 0o700)
                with patch.object(demo, "board", side_effect=[
                    {"name": stored["demo_name"]}, {"name": stored["original_name"]}
                ]), patch.object(demo, "api", return_value=({}, 2)):
                    demo.restore(stored)
                self.assertFalse(json.loads(session.read_text())["rename_pending"])

    def test_batch_outer_success_does_not_hide_child_error(self):
        with patch.object(demo, "api", return_value=([{"200": {}}, {"403": {}}], 10)):
            with redirect_stdout(io.StringIO()), self.assertRaises(demo.DemoError):
                demo.batch(self.config)

    def test_batch_field_commas_do_not_split_child_urls(self):
        with patch.object(demo, "api", return_value=([{"200": {}}, {"200": []}], 10)) as api:
            with redirect_stdout(io.StringIO()):
                demo.batch(self.config)
        children = api.call_args.args[3]["urls"].split(",")
        self.assertEqual(len(children), 2)
        self.assertEqual(parse_qs(urlparse(children[0]).query)["fields"], ["name,url"])
        self.assertEqual(parse_qs(urlparse(children[1]).query)["fields"], ["name,closed"])

    def test_restore_does_not_overwrite_an_external_rename(self):
        with patch.object(demo, "board", return_value={"name": "Someone changed this"}), \
                patch.object(demo, "api") as api:
            with redirect_stdout(io.StringIO()), self.assertRaises(demo.DemoError):
                demo.restore(self.config)
            api.assert_not_called()

    def test_board_url_cannot_target_another_host(self):
        self.assertEqual(demo.board_ref("https://trello.com/b/AbCd1234/demo"), "AbCd1234")
        with self.assertRaises(demo.DemoError):
            demo.board_ref("https://example.com/b/AbCd1234/demo")


if __name__ == "__main__":
    unittest.main()
