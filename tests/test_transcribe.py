import sys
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

    def test_expired_token_is_not_retried(self, *_):
        result, calls = self.call(401)
        self.assertIn("Token expired", result["error"])
        self.assertEqual(calls, 1)

    def test_server_error_is_retried(self, *_):
        self.assertEqual(self.call(500, 200), ({"text": "ok"}, 2))


if __name__ == "__main__":
    unittest.main()
