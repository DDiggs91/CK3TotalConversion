#!/usr/bin/env python3
"""Sort the game's error.log into our errors, known game errors and the rest.

With no log given, it reads the newest one the bridge fetched.
An entry is ours if it names a file in mod/ or an ID with our "tct" prefix.
A known entry is one listed in tools/known-game-errors.txt.
The rest may still be our fault, for example when we removed something the
game expects.

Exit codes: 0 = nothing of ours and nothing new, 1 = something to look at, 2 = no log.
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MOD = REPO / "mod"
RESULTS = REPO / ".bridge" / "results"
# This scripted test fails on purpose. See mod/tests/tct_zz_last_test.txt.
PLANTED_TEST = "tct_last_test_must_fail"
KNOWN = Path(__file__).resolve().with_name("known-game-errors.txt")

# [09:59:31][E][source.cpp:495]: message
START = re.compile(r"^\[\d\d:\d\d:\d\d\](?:\[[^\]]*\])*\[(?P<source>[^\]]+?)(?::\d+)?\]: ?(?P<message>.*)$")
# Matches tct_brave, k_tct_north and the character tct0001.
OUR_ID = re.compile(r"(?<![A-Za-z0-9])tct[_0-9]")
FILE = re.compile(r"[A-Za-z0-9_\-./\\]+\.[a-z0-9]{2,5}\b")


def read_entries(text: str) -> list[str]:
    """Split a log into entries. An entry can go on over several lines."""
    entries: list[list[str]] = []
    for line in text.splitlines():
        match = START.match(line)
        if match:
            # Times and line numbers in the game's own code change between runs and patches.
            entries.append([f"{match['source']}: {match['message'].rstrip()}"])
        elif line.strip():
            # A line that belongs to no entry is kept, so that an unreadable log never looks empty.
            if not entries:
                entries.append([])
            entries[-1].append(line.rstrip())
    return ["\n".join(entry) for entry in entries]


def mod_files(mod: Path = MOD) -> set[str]:
    return {p.relative_to(mod).as_posix().lower() for p in mod.rglob("*") if p.is_file()}


def is_ours(entry: str, files: set[str]) -> bool:
    if OUR_ID.search(entry):
        return True
    return any(name.replace("\\", "/").lower().removeprefix("./") in files for name in FILE.findall(entry))


def read_known(path: Path = KNOWN) -> set[str]:
    if not path.is_file():
        return set()
    lines = path.read_text(encoding="utf-8").splitlines()
    return {line.strip() for line in lines if line.strip() and not line.startswith("#")}


def sort_entries(entries: list[str], files: set[str], known: set[str]) -> dict[str, Counter]:
    """Count each different entry. Known errors are matched by their first line."""
    groups = {"ours": Counter(), "new": Counter(), "known": Counter()}
    for entry in entries:
        if f"({PLANTED_TEST})" in entry:
            groups["known"][entry] += 1
        # Checked first, so that a listed error can never hide one of ours.
        elif is_ours(entry, files):
            groups["ours"][entry] += 1
        elif entry.split("\n")[0] in known:
            groups["known"][entry] += 1
        else:
            groups["new"][entry] += 1
    return groups


def report(log: Path, limit: int = 20) -> int:
    """Print a sorted summary. Returns how many entries need a look."""
    entries = read_entries(log.read_text(encoding="utf-8-sig", errors="replace"))
    groups = sort_entries(entries, mod_files(), read_known())
    titles = {"ours": "From our mod", "new": "Not ours by name, and not seen before"}
    print(f"error.log: {len(entries)} entries, " + ", ".join(f"{sum(g.values())} {name}" for name, g in groups.items()))
    for name, title in titles.items():
        if groups[name]:
            print(f"\n{title}:")
        for entry, count in groups[name].most_common(limit):
            print(f"  {count} x " + entry.replace("\n", "\n      "))
        if len(groups[name]) > limit:
            print(f"  ... and {len(groups[name]) - limit} more kinds. Use tools/errors.py --limit to see them.")
    return sum(groups["ours"].values()) + sum(groups["new"].values())


def failed_tests(log: Path) -> tuple[bool, list[str]]:
    """Say whether the scripted tests ran to the end, and name those that failed."""
    entries = read_entries(log.read_text(encoding="utf-8-sig", errors="replace"))
    names = [m[1] for e in entries if e.startswith("scripted_tests.cpp") for m in [re.search(r"\((\w+)\)$", e.split("\n")[0])] if m]
    return PLANTED_TEST in names, sorted(set(names) - {PLANTED_TEST})


def newest_log() -> Path | None:
    logs = sorted(RESULTS.glob("*/logs/error.log"), key=lambda p: p.parent.parent.name)
    return logs[-1] if logs else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("log", nargs="?", type=Path, help="an error.log (default: the newest one)")
    parser.add_argument("--limit", type=int, default=20, help="most kinds of error to list in each group (default 20)")
    parser.add_argument(
        "--list", action="store_true", help="print each different entry's first line, ready for known-game-errors.txt"
    )
    options = parser.parse_args()
    log = options.log or newest_log()
    if not log or not log.is_file():
        print("No error.log found. Fetch one with: python3 tools/ck3.py logs", file=sys.stderr)
        return 2
    if options.list:
        entries = read_entries(log.read_text(encoding="utf-8-sig", errors="replace"))
        print("\n".join(sorted({entry.split("\n")[0] for entry in entries})))
        return 0
    print(log)
    return 1 if report(log, options.limit) else 0


if __name__ == "__main__":
    sys.exit(main())
