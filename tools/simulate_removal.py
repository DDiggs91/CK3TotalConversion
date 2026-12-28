#!/usr/bin/env python3
"""Show what would break if parts of vanilla were removed, using ck3-tiger.

  simulate_removal.py common/traits           remove one folder
  simulate_removal.py common/traits events    remove several together

It counts broken references in the vanilla files that are left. It says nothing
about what the game's own code needs, so confirm results in the game. Needs
tools/install_tiger.sh and tools/cache_vanilla.py to have been run.
"""

import argparse
import json
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cache_vanilla
import check

# ck3-tiger reports a few hundred different problems from one run to the next,
# so the baseline combines several runs.
BASELINE_RUNS = 6
WORKERS = 3


def broken_references(folders: list[str]) -> set[tuple]:
    game = cache_vanilla.CACHE / "game"
    lines = ['version="1"', 'name="Removal test"', 'supported_version="1.21.*"']
    for folder in folders:
        # replace_path does not cover subfolders, so each one is listed.
        inside = [p for p in sorted((game / folder).rglob("*")) if p.is_dir()]
        lines += [f'replace_path="{p.relative_to(game)}"' for p in [game / folder, *inside]]
    with tempfile.TemporaryDirectory() as mod:
        (Path(mod) / "descriptor.mod").write_text("\n".join(lines) + "\n", encoding="utf-8")
        command = [check.TIGER, "--show-vanilla", "--json", "--game", cache_vanilla.CACHE]
        command += ["--config", check.REPO / "tools/ck3-tiger.conf", mod]
        reports = json.loads(subprocess.run(command, capture_output=True, text=True, check=True).stdout)
    found = set()
    for report in reports:
        if report["severity"] in check.FAILING_SEVERITIES:
            place = report["locations"][0]
            found.add((place["path"], place["linenr"], report["key"], report["message"]))
    return found


def area(path: str) -> str:
    parts = path.split("/")
    return "/".join(parts[:2]) if len(parts) > 2 else parts[0]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folders", nargs="+", help="folders inside vanilla/game to remove together")
    parser.add_argument("--examples", type=int, default=5, help="how many broken references to print")
    options = parser.parse_args()
    if not cache_vanilla.cache_is_current():
        parser.error("run tools/cache_vanilla.py first")
    for folder in options.folders:
        if not (cache_vanilla.CACHE / "game" / folder).is_dir():
            parser.error(f"no such folder in vanilla/game: {folder}")

    with ThreadPoolExecutor(WORKERS) as pool:
        baseline = set().union(*pool.map(broken_references, [[]] * BASELINE_RUNS))
    new = sorted(broken_references(options.folders) - baseline, key=str)
    print(f"{len(new)} new broken references")
    for name, count in Counter(area(item[0]) for item in new).most_common(15):
        print(f"  {count:7} in {name}")
    for path, line, _, message in new[: options.examples]:
        print(f"  {path}:{line}: {message}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
