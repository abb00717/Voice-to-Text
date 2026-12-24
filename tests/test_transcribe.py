import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import transcribe


@patch.object(transcribe, "HEADERS_FILE", __file__)
@patch.object(transcribe, "load_headers", return_value=({}, {}))
@patch.object(transcribe.time, "sleep")
class RetryTest(unittest.TestCase):
    def call(self, *statuses):
        responses = [Mock(status_code=s, json=lambda: {"text": "ok"}) for s in statuses]
        with patch.object(transcribe.requests, "post", side_effect=responses) as post:
            return transcribe.transcribe(__file__), post.call_count

    @patch.object(transcribe, "refresh_token", return_value=False)
    def test_expired_login_is_not_retried(self, *_):
        result, calls = self.call(401)
        self.assertIn("Login expired", result["error"])
        self.assertEqual(calls, 1)

    @patch.object(transcribe, "refresh_token", return_value=True)
    def test_expired_token_is_refreshed_once(self, refresh, *_):
        self.assertEqual(self.call(401, 200), ({"text": "ok"}, 2))
        result, calls = self.call(401, 401)
        self.assertIn("Login expired", result["error"])
        self.assertEqual(calls, 2)
        self.assertEqual(refresh.call_count, 2)

    def test_server_error_is_retried(self, *_):
        self.assertEqual(self.call(500, 200), ({"text": "ok"}, 2))


class RefreshTokenTest(unittest.TestCase):
    ORIGINAL = (
        "Accept\n*/*\nauthorization\nBearer old\ncookie\n"
        f"oai-did=1; {transcribe.SESSION_COOKIE}.0=a; {transcribe.SESSION_COOKIE}.1=b\n"
    )

    def refresh(self, body, cookies):
        jar = transcribe.requests.cookies.cookiejar_from_dict(cookies)
        response = Mock(status_code=200, json=lambda: body, cookies=jar)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "headers.txt")
            path.write_text(self.ORIGINAL)
            with patch.object(transcribe.requests, "get", return_value=response) as get:
                ok = transcribe.refresh_token(str(path))
            self.assertNotIn("authorization", get.call_args.kwargs["headers"])
            return ok, path.read_text(), path.stat().st_mode & 0o777

    def test_token_and_session_are_saved(self):
        ok, text, mode = self.refresh(
            {"accessToken": "new"}, {transcribe.SESSION_COOKIE: "c"}
        )
        self.assertTrue(ok)
        self.assertEqual(mode, 0o600)
        self.assertEqual(
            text,
            "Accept\n*/*\nauthorization\nBearer new\ncookie\n"
            f"oai-did=1; {transcribe.SESSION_COOKIE}=c\n",
        )

    def test_logged_out_session_leaves_the_file_alone(self):
        ok, text, _ = self.refresh({}, {transcribe.SESSION_COOKIE: ""})
        self.assertFalse(ok)
        self.assertEqual(text, self.ORIGINAL)


if __name__ == "__main__":
    unittest.main()
