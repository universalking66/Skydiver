import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import skydiver as sky


class WalkthroughTests(unittest.TestCase):
    def test_examples(self):
        for name, expected in [("stale", "FAIL"), ("healthy", "PASS")]:
            trace = sky.load_trace(ROOT / "examples" / (name + ".json"))
            self.assertEqual(sky.check(trace)[0], expected)
            del trace["edited"]
            self.assertEqual(sky.check(trace)[0], "BLOCKED")

    def test_bad_inputs(self):
        trace = sky.load_trace(ROOT / "examples/healthy.json")
        trace["sorted"] = trace["before"]
        self.assertEqual(sky.check(trace)[0], "BLOCKED")
        self.assertEqual(sky.check(None)[0], "BLOCKED")

    def test_no_retry_after_uncertain_submission(self):
        response = subprocess.CompletedProcess([], 2, json.dumps({"state": "unconfirmed"}))
        with patch.object(subprocess, "run", return_value=response) as call:
            with self.assertRaisesRegex(sky.Blocked, "unconfirmed"):
                sky.skydive("frame", "example.app", "test")
            call.assert_called_once()

    def test_file_checks_without_desktop(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "new.txt"
            args = sky.argparse.Namespace(bundle="example.app", task="test", file=file, equals="ok")
            with patch.object(sky, "preflight"), patch.object(sky, "capture") as capture:
                self.assertRaises(sky.Blocked, sky.run, args, Path(tmp))
                capture.side_effect = lambda *_: file.write_text("ok")
                self.assertEqual(sky.run(args, Path(tmp))[0], "PASS")
                self.assertRaises(sky.Blocked, sky.run, args, Path(tmp))
                file.unlink()
                capture.side_effect = lambda *_: file.write_text("different")
                self.assertEqual(sky.run(args, Path(tmp))[0], "FAIL")


if __name__ == "__main__":
    unittest.main()
