import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import polish


@patch.object(polish, "KEY_FILE", __file__)
class PolishTest(unittest.TestCase):
    def call(self, content="你好。", finish_reason="stop", status=200):
        choice = {"message": {"content": content}, "finish_reason": finish_reason}
        response = Mock(
            status_code=status, text="denied", json=lambda: {"choices": [choice]}
        )
        with patch.object(polish.requests, "post", return_value=response):
            return polish.polish("嗯你好")

    def test_returns_cleaned_text(self):
        self.assertEqual(self.call(" 你好。\n"), "你好。")

    def test_unusable_answers_raise(self):
        for case in (
            {"finish_reason": "length"},
            {"content": ""},
            {"content": None},
            {"status": 401},
        ):
            with self.subTest(case), self.assertRaises(RuntimeError):
                self.call(**case)


if __name__ == "__main__":
    unittest.main()
