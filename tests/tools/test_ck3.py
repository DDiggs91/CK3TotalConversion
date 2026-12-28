"""Tests for tools/ck3.py. Run: python3 -m unittest discover tests/tools"""

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ck3


class SendTest(unittest.TestCase):
    def test_an_old_helper_may_not_launch(self):
        # It may not know how to pass on our replace_path lines, so a try would prove nothing.
        status = {"beat": 1, "version": ck3.HELPER_VERSION - 1}
        with mock.patch.object(ck3, "live_status", return_value=status), contextlib.redirect_stderr(io.StringIO()):
            result, _ = ck3.send("launch", {}, 1)
        self.assertFalse(result["ok"])
        self.assertIn("out of date", result["error"])


if __name__ == "__main__":
    unittest.main()
