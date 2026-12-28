"""Tests for tools/try_mod.py. Run: python3 -m unittest discover tests/tools"""

import argparse
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ck3
import errors
import try_mod

FAILED = "[18:07:44][E][scripted_tests.cpp:332]: expect failed atfile: tests/a.txt line: 3 (%s)\n"


class FakeBridge:
    """Stands in for the helper and the game."""

    def __init__(self, folder: Path, log: str | None = "", freezes: bool = False, crashes: bool = False, logs_data=None):
        self.folder, self.log, self.freezes, self.crashes = folder, log, freezes, crashes
        self.logs_data = logs_data or {}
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
            (self.folder / "run/logs").mkdir(parents=True, exist_ok=True)
            if self.log is not None:
                (self.folder / "run/logs/error.log").write_text(self.log, encoding="utf-8")
            return {"ok": True, "error": None, "data": self.logs_data}, self.folder / "run"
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
        clock = iter(range(0, 10**9, 10))
        with tempfile.TemporaryDirectory() as folder:
            fake = FakeBridge(Path(folder), **bridge)
            output = io.StringIO()
            with (
                mock.patch.object(ck3, "send", fake.send),
                mock.patch.object(ck3, "live_status", fake.live_status),
                mock.patch.object(ck3, "REPO", Path(folder)),
                mock.patch.object(errors, "RESULTS", Path(folder)),
                mock.patch.object(try_mod.time, "sleep"),
                mock.patch.object(try_mod.time, "monotonic", lambda: next(clock)),
                mock.patch.object(sys, "argv", ["try_mod.py", *arguments]),
                contextlib.redirect_stdout(output),
            ):
                code = try_mod.main()
        return code, output.getvalue(), fake.sent

    def test_all_steps_pass(self):
        code, output, sent = self.run_main(log=FAILED % errors.PLANTED_TEST)
        self.assertEqual(code, 0, output)
        self.assertIn("Every scripted test passed", output)
        self.assertEqual(sent.count("launch"), 3)
        self.assertEqual(sent.count("test"), 1)

    def test_errors_in_the_log_do_not_count_as_a_pass(self):
        code, output, _ = self.run_main("--only", "play", log="[09:59:34][E][data.cpp:10]: Missing trait tct_brave\n")
        self.assertEqual(code, 1)
        self.assertIn("tct_brave", output)

    def test_a_failed_scripted_test_is_named(self):
        log = FAILED % "tct_traits_work" + FAILED % errors.PLANTED_TEST
        code, output, _ = self.run_main("--only", "tests", log=log)
        self.assertEqual(code, 1)
        self.assertIn("Test failed: tct_traits_work", output)
        self.assertNotIn(f"Test failed: {errors.PLANTED_TEST}", output)

    def test_scripted_tests_that_never_ran_do_not_count_as_a_pass(self):
        code, output, _ = self.run_main("--only", "tests", log="")
        self.assertEqual(code, 1)
        self.assertIn("did not run to the end", output)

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

    def test_a_crash_report_does_not_count_as_a_pass(self):
        code, output, _ = self.run_main("--only", "play", logs_data={"crashed": True})
        self.assertEqual(code, 1)
        self.assertIn("crash report", output)

    def test_no_bridge(self):
        with mock.patch.object(ck3, "live_status", return_value=None), mock.patch.object(sys, "argv", ["try_mod.py"]):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(try_mod.main(), 3)


class WatchTest(unittest.TestCase):
    RUNNING = {"state": "running", "responding": True}
    FROZEN = {"state": "running", "responding": False}
    CLOSING = {"state": "closing"}

    def watch(self, *games, until_closed=False):
        """Watch for 0.5 minutes, which is one look, on a clock that moves 10 seconds each time it is read."""
        clock = iter(range(0, 10**9, 10))
        states = iter([{"game": game} for game in games])
        with (
            mock.patch.object(ck3, "live_status", lambda: next(states)),
            mock.patch.object(try_mod.time, "sleep"),
            mock.patch.object(try_mod.time, "monotonic", lambda: next(clock)),
        ):
            try_mod.watch(0.5, until_closed)

    def closed(self, exit_code=0, stop_reason=None):
        return {"state": "closed", "exit_code": exit_code, "stop_reason": stop_reason}

    def test_a_crash_just_before_the_time_is_up_is_noticed(self):
        with self.assertRaises(try_mod.GameFailed):
            self.watch(self.CLOSING, self.closed(-1))

    def test_a_game_that_is_frozen_when_the_time_is_up_must_recover(self):
        self.watch(self.FROZEN, self.RUNNING)
        with self.assertRaises(try_mod.GameFailed):
            self.watch(*[self.FROZEN] * 20)

    def test_an_unknown_exit_code_is_not_a_pass(self):
        self.watch(self.closed(0), until_closed=True)
        with self.assertRaises(try_mod.GameFailed):
            self.watch(self.closed(None), until_closed=True)

    def test_closing_the_game_ourselves_is_not_blamed_on_the_game(self):
        with self.assertRaises(try_mod.StepFailed) as caught:
            self.watch(self.closed(0, "time limit reached"), until_closed=True)
        self.assertNotIsInstance(caught.exception, try_mod.GameFailed)


class FailureTest(unittest.TestCase):
    def test_the_game_is_closed_and_the_first_problem_kept_when_the_logs_fail(self):
        sent = []

        def send(command, args, timeout):
            sent.append(command)
            return {"ok": command != "logs", "error": "disk full", "data": {}}, Path("unused")

        options = argparse.Namespace(no_mod=False, minutes=1, title="k_tct_north")
        with (
            mock.patch.object(ck3, "send", send),
            mock.patch.object(ck3, "live_status", return_value={"game": {"state": "closed"}}),
            mock.patch.object(try_mod, "watch", side_effect=try_mod.GameFailed("crash")),
            contextlib.redirect_stdout(io.StringIO()) as output,
        ):
            with self.assertRaisesRegex(try_mod.GameFailed, "crash"):
                try_mod.run_step("history", options)
        self.assertEqual(sent, ["launch", "logs"])
        self.assertIn("disk full", output.getvalue())


if __name__ == "__main__":
    unittest.main()
