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
    def run_with(self, result):
        """Run a full session in a fresh directory and return the files left in output/."""

        def fake_record(path, stop_event):
            Path(path).write_bytes(b"audio")

        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "output")
            with (
                patch.multiple(
                    main,
                    OUTPUT_DIR=out,
                    RECORDING_PATH=os.path.join(out, "a.wav"),
                    OUTPUT_PATH=os.path.join(out, "a.txt"),
                    LOCK_FILE=os.path.join(tmp, "lock"),
                ),
                patch.object(main, "notify"),
                patch.object(main, "copy_text"),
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


if __name__ == "__main__":
    unittest.main()
