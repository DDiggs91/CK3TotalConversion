#!/usr/bin/env python3
"""Find which removed vanilla folder stops the game from loading.

mod/descriptor.mod drops vanilla folders with replace_path lines. If the game
crashes or freezes with all of them dropped, this puts some back, tries again
through the bridge, and halves the search each time. About nine tries find one
folder out of 300. It goes on until the game loads.

  find_folder.py                 check that the game loads its files (fast)
  find_folder.py --step play     check that it runs once a ruler is chosen
  find_folder.py --list          only show how many folders would be searched

It changes mod/descriptor.mod while it works and puts it back at the end. If it
is killed, restore the file with: git checkout mod/descriptor.mod

It tries prefixes of the list, so it assumes that dropping more folders never
cures a problem. When two folders depend on each other, it can name only one.

Exit codes: 0 = found, or nothing was wrong, 1 = could not tell, 3 = no bridge.
"""

import argparse
import re
import sys
from collections.abc import Callable
from pathlib import Path

import ck3
import try_mod

DESCRIPTOR = Path(__file__).resolve().parent.parent / "mod/descriptor.mod"
DROPPED = re.compile(r'^replace_path="((?:common|events|history)(?:/[^"]*)?)"$', re.MULTILINE)


class GiveUp(Exception):
    pass


def without(text: str, folders: list[str]) -> str:
    """The descriptor's text, with these folders no longer dropped."""
    lines = {f'replace_path="{folder}"' for folder in folders}
    return "\n".join(line for line in text.splitlines() if line.strip() not in lines) + "\n"


def search(folders: list[str], loads: Callable[[list[str]], bool], max_runs: int) -> list[str]:
    """Return the folders that must be kept. loads(dropped) says if the game loads."""
    runs = 0

    def try_dropping(dropped: list[str]) -> bool:
        nonlocal runs
        if runs == max_runs:
            raise GiveUp(f"stopped after {max_runs} tries")
        runs += 1
        result = loads(dropped)
        print(f"Try {runs}: {len(dropped)} folders dropped: {'loads' if result else 'FAILS'}", flush=True)
        return result

    if try_dropping(folders):
        return []
    if not try_dropping([]):
        raise GiveUp("it fails even with every vanilla folder kept, so the cause is in our own files")
    keep: list[str] = []
    while True:
        rest = [folder for folder in folders if folder not in keep]
        good, bad = 0, len(rest)  # Dropping the first `good` loads, the first `bad` fails
        while bad - good > 1:
            middle = (good + bad) // 2
            if try_dropping(rest[:middle]):
                good = middle
            else:
                bad = middle
        keep.append(rest[bad - 1])
        print(f"Needed: {keep[-1]}", flush=True)
        if try_dropping([folder for folder in folders if folder not in keep]):
            return keep


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--step", choices=("history", "play"), default="history", help="what the game must manage")
    parser.add_argument("--minutes", type=float, default=8, help="how long each try may take (default 8)")
    parser.add_argument("--max-runs", type=int, default=40, help="give up after this many tries (default 40)")
    parser.add_argument("--title", default="k_tct_north", help="whose ruler to play (default k_tct_north)")
    parser.add_argument("--list", action="store_true", help="start nothing")
    options = parser.parse_args()
    options.no_mod = False

    original = DESCRIPTOR.read_text(encoding="utf-8")
    folders = DROPPED.findall(original)
    print(f"{len(folders)} vanilla folders are dropped")
    if options.list or not folders:
        return 0
    if ck3.live_status() is None:
        print(ck3.NOT_RUNNING, file=sys.stderr)
        return 3
    if try_mod.is_running():
        print("A game is already running. Close it with: python3 tools/ck3.py stop", file=sys.stderr)
        return 1

    def loads(dropped: list[str]) -> bool:
        kept = set(folders) - set(dropped)
        DESCRIPTOR.write_text(without(original, sorted(kept)), encoding="utf-8", newline="\n")
        try:
            try_mod.run_step(options.step, options)
        except try_mod.GameFailed:
            return False
        return True

    try:
        keep = search(folders, loads, options.max_runs)
    except (GiveUp, try_mod.StepFailed) as problem:
        print(f"Could not tell: {problem}")
        return 1
    finally:
        DESCRIPTOR.write_text(original, encoding="utf-8", newline="\n")
    if not keep:
        print("The game loads with everything dropped.")
        return 0
    print("\nThe game loads once these are kept:")
    print("\n".join(f"  {folder}" for folder in keep))
    print("Find out what the game needs from each, and add a small version of it to mod/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
