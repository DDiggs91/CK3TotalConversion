"""Tests for tools/try_mod.py. Run: python3 -m unittest discover tests/tools"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ck3
import try_mod


class FakeBridge:
    """Stands in for the helper and the game."""

    def __init__(self, folder: Path, log: str | None = "", freezes: bool = False, crashes: bool = False):
        self.folder, self.log, self.freezes, self.crashes = folder, log, freezes, crashes
        self.sent, self.mode = [], None
        self.game = {"state": "not started"}

    def send(self, command, args, timeout):
        self.sent.append(command)
        if command == "launch":
            self.mode = args["mode"]
            self.game = {"state": "running", "responding": not self.freezes, "windows": ["Crusader Kings III"]}
        elif command == "stop":
            self.game = {"state": "closed", "exit_code": 0, "stop_reason": "requested"}
        elif command == "logs":
            (self.folder / "logs").mkdir(exist_ok=True)
            if self.log is not None:
                (self.folder / "logs/error.log").write_text(self.log, encoding="utf-8")
        return {"ok": True, "error": None, "data": {}}, self.folder

    def live_status(self, timeout=20):
        status = {"beat": 1, "version": 3, "game": dict(self.game)}
        if self.game["state"] == "running" and self.crashes:
            self.game = {"state": "closed", "exit_code": -1, "stop_reason": None}
        elif self.game["state"] == "running" and self.mode == "history" and not self.freezes:
            self.game = {"state": "closed", "exit_code": 0, "stop_reason": None}
        return status


class TryModTest(unittest.TestCase):
    def run_main(self, *arguments, **bridge):
        clock = iter(range(0, 10**9, 20))
        with tempfile.TemporaryDirectory() as folder:
            fake = FakeBridge(Path(folder), **bridge)
            output = io.StringIO()
            with (
                mock.patch.object(ck3, "send", fake.send),
                mock.patch.object(ck3, "live_status", fake.live_status),
                mock.patch.object(ck3, "REPO", Path(folder)),
                mock.patch.object(try_mod.time, "sleep"),
                mock.patch.object(try_mod.time, "monotonic", lambda: next(clock)),
                mock.patch.object(sys, "argv", ["try_mod.py", *arguments]),
                contextlib.redirect_stdout(output),
            ):
                code = try_mod.main()
        return code, output.getvalue(), fake.sent

    def test_all_steps_pass(self):
        code, output, sent = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertEqual(sent.count("launch"), 3)
        self.assertEqual(sent.count("test"), 1)

    def test_errors_in_the_log_do_not_count_as_a_pass(self):
        code, output, _ = self.run_main("--only", "play", log="[09:59:34][E][data.cpp:10]: Missing trait tct_brave\n")
        self.assertEqual(code, 1)
        self.assertIn("tct_brave", output)

    def test_a_missing_log_does_not_count_as_a_pass(self):
        code, output, _ = self.run_main("--only", "play", log=None)
        self.assertEqual(code, 1)
        self.assertIn("not a pass", output)

    def test_a_crash_stops_the_run_and_still_fetches_logs(self):
        code, output, sent = self.run_main(crashes=True)
        self.assertEqual(code, 1)
        self.assertIn("exit code -1", output)
        self.assertEqual(sent, ["launch", "logs"])

    def test_a_frozen_game_is_reported_and_closed(self):
        code, output, sent = self.run_main("--only", "play", freezes=True)
        self.assertEqual(code, 1)
        self.assertIn("froze", output)
        self.assertEqual(sent, ["launch", "screenshot", "logs", "stop"])

    def test_no_bridge(self):
        with mock.patch.object(ck3, "live_status", return_value=None), mock.patch.object(sys, "argv", ["try_mod.py"]):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(try_mod.main(), 3)


if __name__ == "__main__":
    unittest.main()
