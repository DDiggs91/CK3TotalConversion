"""Tests for tools/try_windows.py. Run: python3 -m unittest discover tests/tools"""

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import try_windows
from trim_vanilla import parse


class TryWindowsTest(unittest.TestCase):
    def run_main(self, runs, *words):
        """Run main with prepared answers. Returns the exit code, the windows asked for in each run, and the output."""
        asked = []

        def fake(windows, *_):
            asked.append(list(windows))
            return runs.pop(0)

        out = io.StringIO()
        with (
            mock.patch.object(try_windows, "try_windows", fake),
            mock.patch.object(try_windows, "WINDOWS", {"one": "", "two": "", "three": "", "four": ""}),
            mock.patch.object(try_windows.ck3, "live_status", return_value={}),
            mock.patch.object(try_windows.try_mod, "is_running", return_value=False),
            mock.patch.object(sys, "argv", ["try_windows.py", *words]),
            contextlib.redirect_stdout(out),
        ):
            return try_windows.main(), asked, out.getvalue()

    def test_the_script_can_be_read_and_names_every_window(self):
        text = try_windows.script(try_windows.WINDOWS, "add_gold = 1").lstrip("\ufeff")
        names = [node.key for node in parse(text)]
        self.assertEqual(len(names), len(try_windows.WINDOWS) + 3)  # two that start it, and the end
        self.assertIn("add_gold = 1", text)

    def test_all_windows_opened(self):
        code, asked, _ = self.run_main([(["one", "two", "three", "four", "END"], True)])
        self.assertEqual((code, len(asked)), (0, 1))

    def test_a_crash_is_reported_without_another_start(self):
        code, asked, out = self.run_main([(["one", "two"], False)])
        self.assertEqual((code, len(asked)), (1, 1))
        self.assertIn("two crashed the game", out)
        self.assertIn('--start "three"', out)

    def test_an_unexpected_stop_is_not_called_a_crash(self):
        code, asked, out = self.run_main([(["one"], True)])
        self.assertEqual((code, len(asked)), (1, 1))
        self.assertIn("one stopped the script", out)

    def test_a_pausing_window_opens_alone(self):
        code, asked, _ = self.run_main([(["royal_court"], True)], "royal_court")
        self.assertEqual((code, asked), (0, [["royal_court"]]))

    def test_an_unknown_name_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.run_main([], "nothing_like_this")

    def test_nothing_opened_is_a_failure(self):
        self.assertEqual(self.run_main([([], False)])[0], 1)

    def test_can_open_only_some(self):
        _, asked, _ = self.run_main([(["two", "END"], True)], "tw")
        self.assertEqual(asked, [["two"]])


if __name__ == "__main__":
    unittest.main()
