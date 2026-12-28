#!/usr/bin/env python3
"""Run CK3 on the Windows host through the bridge. See bridge/README.md.

Exit codes: 0 = done, 1 = refused or failed, 3 = the bridge is not running.
"""

import argparse
import json
import shutil
import sys
import time
import uuid
from pathlib import Path

import errors

REPO = Path(__file__).resolve().parent.parent
BRIDGE = REPO / ".bridge"
KEEP_RESULTS = 20
HELPER_VERSION = 3  # keep in step with $HelperVersion in bridge/windows/ck3-bridge.ps1
NOT_RUNNING = "The bridge is not running. Ask the owner to open 'Start CK3 bridge.cmd' on Windows."


def read_json(path: Path) -> dict | None:
    """Read a file that the helper may be replacing at this moment."""
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def live_status(timeout: float = 30) -> dict | None:
    """Return the helper's status, or None if its beat does not change."""
    first = read_json(BRIDGE / "status.json")
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        time.sleep(0.4)
        status = read_json(BRIDGE / "status.json")
        if status and first and status["beat"] != first["beat"]:
            return status
        first = first or status
    return None


def prune_results() -> None:
    folders = sorted((p for p in (BRIDGE / "results").iterdir() if p.is_dir()), key=lambda p: p.name)
    for folder in folders[:-KEEP_RESULTS]:
        shutil.rmtree(folder, ignore_errors=True)


def send(command: str, args: dict, timeout: float) -> tuple[dict, Path]:
    """Send one request and wait for its result."""
    status = live_status()
    if status is None:
        print(NOT_RUNNING, file=sys.stderr)
        sys.exit(3)
    if status["version"] < HELPER_VERSION:
        problem = "The installed helper is out of date. Ask the owner to run install.ps1 again."
        if command == "launch":
            # An old helper may start the game with an old copy of the mod's settings.
            return {"ok": False, "error": problem, "data": None}, BRIDGE / "results"
        print(f"Warning: {problem}", file=sys.stderr)
    prune_results()
    request_id = f"{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    request = BRIDGE / "requests" / f"{request_id}.json"
    temp = request.with_suffix(".tmp")
    temp.write_text(json.dumps({"command": command, "args": args}), encoding="utf-8")
    temp.rename(request)

    folder = BRIDGE / "results" / request_id
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        result = read_json(folder / "result.json")
        if result:
            return result, folder
        time.sleep(0.5)
    request.unlink(missing_ok=True)
    return {"ok": False, "error": f"No answer within {timeout:.0f} seconds.", "data": None}, folder


def summarise_errors(folder: Path) -> None:
    log = folder / "logs/error.log"
    if log.is_file():
        errors.report(log)
    else:
        print("error.log: not written since launch")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="show whether the bridge and the game are running")
    launch = commands.add_parser("launch", help="start the game")
    launch.add_argument("--mode", choices=["menu", "play", "history", "automated", "console"], default="menu")
    launch.add_argument("--title", help="play mode: title of the ruler to play, such as k_tct_north")
    launch.add_argument("--bookmark", help="bookmark to start from")
    launch.add_argument("--console", help="console mode: run this console command, then exit")
    launch.add_argument("--no-mod", action="store_true", help="start the unmodified game")
    launch.add_argument("--nographics", action="store_true")
    launch.add_argument("--max-minutes", type=int, help="close the game after this long (default 30)")
    commands.add_parser("stop", help="close the game")
    commands.add_parser("logs", help="fetch logs and crash reports since the last launch")
    commands.add_parser("screenshot", help="take a picture of the game window")
    test = commands.add_parser("test", help="run a test from tests/bridge")
    test.add_argument("name")
    test.add_argument("--timeout", type=int, default=900, help="seconds to wait for the test (default 900)")
    options = parser.parse_args()

    if options.command == "status":
        status = live_status()
        print(json.dumps(status, indent=2) if status else NOT_RUNNING)
        return 0 if status else 3

    args, timeout = {}, 60
    if options.command == "launch":
        args = {"mode": options.mode, "mod": not options.no_mod, "nographics": options.nographics}
        for name in ("title", "bookmark", "console", "max_minutes"):
            if getattr(options, name) is not None:
                args[name] = getattr(options, name)
    elif options.command == "test":
        args = {"name": options.name}
        timeout = options.timeout

    result, folder = send(options.command, args, timeout)
    if not result["ok"]:
        print(f"Failed: {result['error']}", file=sys.stderr)
        return 1
    print(json.dumps(result["data"], indent=2))
    if options.command in ("logs", "screenshot", "test"):
        print(f"Files: {folder.relative_to(REPO)}")
    if options.command == "logs":
        summarise_errors(folder)
    return 0


if __name__ == "__main__":
    sys.exit(main())
