import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from beautify import convert_to_fullwidth


class ConvertTest(unittest.TestCase):
    def test_convert(self):
        cases = {
            "你好,世界.": "你好，世界。",
            "真的嗎?!": "真的嗎？！",
            "等等...": "等等。。。",
            "我在用 Python.": "我在用 Python。",
            "你好,world": "你好，world",
            "圓周率是 3.14.": "圓周率是 3.14。",
            "會議在 12:30, 共 1,000 人": "會議在 12:30， 共 1,000 人",
            "看 https://example.com/a?b=1, 謝謝": "看 https://example.com/a?b=1， 謝謝",
            "打開 .env 檔": "打開 .env 檔",
            "Hello, world. This is fine.": "Hello, world. This is fine.",
            "Hello, world. 你好,世界.": "Hello, world. 你好，世界。",
            "你好.\nHello, world.\n": "你好。\nHello, world.\n",
            "他說 OK,then 走": "他說 OK，then 走",
            "用Python,Java,還有Go": "用Python，Java，還有Go",
            "看 https://example.com/a,b?c=1,謝謝": "看 https://example.com/a,b?c=1，謝謝",
            "共 1,000,000 人": "共 1,000,000 人",
            "OK. 我知道了.": "OK。 我知道了。",
            "OK. Fine.": "OK. Fine.",
            "": "",
        }
        for text, expected in cases.items():
            with self.subTest(text):
                self.assertEqual(convert_to_fullwidth(text), expected)


if __name__ == "__main__":
    unittest.main()
