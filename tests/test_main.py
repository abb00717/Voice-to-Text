import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import main


class RecordingTest(unittest.TestCase):
    def run_with(self, result, polish=None):
        """Run a full session in a fresh directory and return the files left in output/.

        polish: Mock arguments for polish(). None runs without a key.
        """

        def fake_record(path, stop_event):
            Path(path).write_bytes(b"audio")

        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "output")
            key = os.path.join(tmp, "key")
            if polish:
                Path(key).touch()
            with (
                patch.multiple(
                    main,
                    OUTPUT_DIR=out,
                    RECORDING_PATH=os.path.join(out, "a.wav"),
                    OUTPUT_PATH=os.path.join(out, "a.txt"),
                    RAW_PATH=os.path.join(out, "a.raw.txt"),
                    LOCK_FILE=os.path.join(tmp, "lock"),
                ),
                patch.object(main, "notify"),
                patch.object(main, "copy_text") as self.copy_text,
                patch("polish.KEY_FILE", key),
                patch("polish.polish", **(polish or {})),
                patch.dict(sys.modules, record=types.SimpleNamespace(record=fake_record)),
                patch("transcribe.transcribe", return_value=result),
            ):
                main.start_recording()
            return sorted(os.listdir(out))

    def test_failure_keeps_audio(self):
        self.assertEqual(self.run_with({"error": "expired"}), ["a.wav"])

    def test_empty_result_keeps_audio(self):
        self.assertEqual(self.run_with({"text": ""}), ["a.wav"])

    def test_success_removes_audio(self):
        self.assertEqual(self.run_with({"text": "你好"}), ["a.txt"])
        self.copy_text.assert_called_once_with("你好")

    def test_polished_text_is_copied_and_original_kept(self):
        files = self.run_with({"text": "嗯你好"}, {"return_value": "你好."})
        self.assertEqual(files, ["a.raw.txt", "a.txt"])
        self.copy_text.assert_called_once_with("你好。")

    def test_polish_failure_falls_back_to_transcript(self):
        files = self.run_with({"text": "嗯你好"}, {"side_effect": RuntimeError})
        self.assertEqual(files, ["a.txt"])
        self.copy_text.assert_called_once_with("嗯你好")


if __name__ == "__main__":
    unittest.main()
