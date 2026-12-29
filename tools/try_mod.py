#!/usr/bin/env python3
"""Load the mod in the game through the bridge and say how far it got.

It goes from the quickest check to the slowest and stops at the first failure:

  1. history   load all the game's files and history, then exit
  2. play      start as a ruler, wait, and take a picture
  3. tests     run the scripted tests whose names start with "tct_"

  try_mod.py                    run all three
  try_mod.py --only history     run one of them
  try_mod.py --no-mod           try the unmodified game (without step 3)

The logs and the picture of each step are kept in .bridge/results/.

Exit codes: 0 = every step ran and no log has errors to look at, 1 = a step
failed or a log has errors, 3 = the bridge is not running.
"""

import argparse
import math
import sys
import time
from pathlib import Path

import ck3
import errors

STEPS = ("history", "play", "tests")
FROZEN_SECONDS = 180
LOG_SECONDS = 8


class StepFailed(Exception):
    pass


class GameFailed(StepFailed):
    """The game itself crashed or froze, or did not finish in time. find_folder.py blames the mod for this."""


def ask(command: str, args: dict | None = None, timeout: float = 90) -> tuple[dict, Path]:
    result, folder = ck3.send(command, args or {}, timeout)
    if not result["ok"]:
        raise StepFailed(f"'{command}' failed: {result['error']}")
    return result["data"], folder


def watch(minutes: float, until_closed: bool, poll: float = 5) -> None:
    """Wait for the game to close by itself, or for it to stay open for the given time."""
    end = time.monotonic() + minutes * 60
    last_answer = time.monotonic()
    healthy = False
    # A game that is frozen or closing when the time is up has not passed yet.
    while time.monotonic() < end or not (until_closed or healthy):
        time.sleep(poll)
        status = ck3.live_status()
        if status is None:
            raise StepFailed("the bridge stopped")
        game = status["game"]
        if game["state"] == "not started":
            raise StepFailed("the bridge was restarted")
        if game["state"] == "closed":
            if game.get("stop_reason"):
                raise StepFailed(f"the bridge closed the game: {game['stop_reason']}")
            if until_closed and game.get("exit_code") == 0:
                return
            raise GameFailed(f"the game closed (exit code {game.get('exit_code')})")
        healthy = game["state"] == "running" and game.get("responding", True)
        if healthy or game["state"] != "running":
            last_answer = time.monotonic()
        elif time.monotonic() - last_answer > FROZEN_SECONDS:
            raise GameFailed(f"the game froze. Its windows: {', '.join(game.get('windows', []))}")
    if until_closed:
        raise GameFailed(f"the game was still running after {minutes:g} minutes")


def collect(picture: bool) -> int:
    """Fetch the picture and logs. Returns how many log entries need a look."""
    if picture:
        try:
            data, folder = ask("screenshot")
            print(f"Picture: {(folder / 'screenshot.png').relative_to(ck3.REPO)}")
            if data.get("method") == "blank":
                print("The picture is blank, so it shows nothing about the game.")
        except StepFailed as problem:
            print(f"No picture: {problem}")
    data, folder = ask("logs")
    print(f"Logs: {(folder / 'logs').relative_to(ck3.REPO)}")
    crashes = 1 if data.get("crashed") else 0
    if crashes:
        print("The game wrote a crash report, which is with the logs. That is not a pass.")
    log = folder / "logs/error.log"
    if not log.is_file():
        print("error.log: not written since launch, so there is nothing to check. That is not a pass.")
        return crashes + 1
    return crashes + errors.report(log)


def judge_tests() -> int:
    """Read the result of the scripted tests from the newest log. Returns how many failed."""
    log = errors.newest_log()
    finished, failed = errors.failed_tests(log) if log else (False, [])
    for name in failed:
        print(f"Test failed: {name}")
    if not finished:
        print("The scripted tests did not run to the end. That is not a pass.")
    elif not failed:
        print("Every scripted test passed.")
    return len(failed) + (not finished)


def is_running() -> bool:
    status = ck3.live_status()
    return bool(status) and status["game"]["state"] != "closed" and status["game"]["state"] != "not started"


def close_game() -> None:
    if ck3.live_status() is None:
        raise StepFailed("the bridge stopped, so the game may still be open")
    if not is_running():
        return
    ask("stop")
    end = time.monotonic() + 60
    while is_running():
        if time.monotonic() > end:
            raise StepFailed("the game did not close")
        time.sleep(2)


def run_step(step: str, options: argparse.Namespace) -> int:
    """Run one step. Returns how many log entries need a look."""
    launch = {"mode": "history" if step == "history" else "play", "mod": not options.no_mod}
    # The bridge closes the game after 30 minutes unless told otherwise. This leaves time for the tests.
    launch["max_minutes"] = max(30, math.ceil(options.minutes) + 20)
    if step != "history":
        launch["title"] = options.title
    ask("launch", launch)
    try:
        if step == "history":
            watch(options.minutes, until_closed=True)
        else:
            watch(options.minutes, until_closed=False)
            if step == "tests":
                ask("test", {"name": "scripted_tests"}, timeout=300)
                # The game always freezes after its last test, so don't wait for it to answer.
                time.sleep(LOG_SECONDS)
    except StepFailed as problem:
        print(f"FAILED: {problem}")
        try:
            collect(picture=is_running())
        except StepFailed as another:
            print(f"No logs: {another}")
        try:
            close_game()
        except StepFailed as another:
            # Said here, so that the first problem is still the one reported.
            print(f"Could not close the game: {another}")
        raise
    # The game is frozen after the tests, so there is nothing to take a picture of.
    found = collect(picture=step == "play")
    if step == "tests":
        found += judge_tests()
    close_game()
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", choices=STEPS, help="run just this step")
    parser.add_argument("--no-mod", action="store_true", help="try the unmodified game")
    parser.add_argument("--title", default="k_tct_north", help="whose ruler to play (default k_tct_north)")
    parser.add_argument("--minutes", type=float, default=3, help="how long to let the game load and run in each step (default 3)")
    options = parser.parse_args()
    steps = [options.only] if options.only else [s for s in STEPS if not (options.no_mod and s == "tests")]
    if options.no_mod and options.title.startswith("k_tct"):
        options.title = "k_england"
    if ck3.live_status() is None:
        print(ck3.NOT_RUNNING, file=sys.stderr)
        return 3
    if is_running():
        print("A game is already running. Close it with: python3 tools/ck3.py stop", file=sys.stderr)
        return 1

    to_look_at = 0
    for step in steps:
        print(f"\n== {step} ==", flush=True)
        try:
            to_look_at += run_step(step, options)
        except StepFailed as problem:
            print(f"Stopped at '{step}': {problem}")
            return 1
        print(f"'{step}' ran to the end.")
    print(f"\nEvery step ran. Log entries to look at: {to_look_at}")
    return 1 if to_look_at else 0


if __name__ == "__main__":
    sys.exit(main())
