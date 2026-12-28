#!/usr/bin/env python3
"""Drop vanilla's content by listing its folders in mod/descriptor.mod.

  clear_vanilla.py                     update descriptor.mod
  clear_vanilla.py --check             only say whether it is up to date
  clear_vanilla.py --keep common/laws  also keep a folder this time, to find
                                       out which missing folder causes a problem

Every folder inside common/, events/ and history/ is dropped, except those
listed in tools/vanilla-keep.txt. Run it again after a game update, because
new vanilla folders come back until they are listed. replace_path lines for
other places, such as map_data, are left alone.

Exit codes: 0 = done or up to date, 1 = out of date, 2 = could not run.
"""

import argparse
import re
import sys
from pathlib import Path

import cache_vanilla

REPO = Path(__file__).resolve().parent.parent
DESCRIPTOR = REPO / "mod/descriptor.mod"
KEEP = Path(__file__).resolve().with_name("vanilla-keep.txt")
CLEARED = ("common", "events", "history")
LINE = re.compile(r'^replace_path="(?:%s)(?:/[^"]*)?"$' % "|".join(CLEARED))


def read_keep(path: Path = KEEP) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.strip().rstrip("/") for line in lines if line.strip() and not line.startswith("#")]


def folders_to_drop(game: Path, keep: list[str]) -> list[str]:
    """List every folder that directly holds files. replace_path does not cover subfolders."""
    found = []
    for top in CLEARED:
        for folder in [game / top, *(game / top).rglob("*")]:
            if not folder.is_dir():
                continue
            name = folder.relative_to(game).as_posix()
            kept = any(name == k or name.startswith(k + "/") for k in keep)
            # common/ itself holds one loose file, which the interface uses.
            if not kept and name != "common" and any(p.is_file() for p in folder.iterdir()):
                found.append(name)
    return sorted(found)


def update(text: str, folders: list[str]) -> str:
    lines = [line for line in text.splitlines() if not LINE.match(line.strip())]
    return "\n".join(lines + [f'replace_path="{folder}"' for folder in folders]) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="change nothing")
    parser.add_argument("--keep", nargs="+", default=[], metavar="FOLDER", help="more folders to keep this time")
    options = parser.parse_args()
    if not cache_vanilla.cache_is_current():
        print("Run tools/cache_vanilla.py first.", file=sys.stderr)
        return 2
    game = cache_vanilla.CACHE / "game"
    keep = read_keep() + [folder.rstrip("/") for folder in options.keep]
    missing = [folder for folder in keep if not (game / folder).is_dir()]
    if missing:
        print(f"Not in vanilla: {', '.join(missing)}", file=sys.stderr)
        return 2

    old = DESCRIPTOR.read_text(encoding="utf-8")
    folders = folders_to_drop(game, keep)
    new = update(old, folders)
    if options.check:
        print("descriptor.mod is up to date" if old == new else "descriptor.mod is out of date: run tools/clear_vanilla.py")
        return 0 if old == new else 1
    DESCRIPTOR.write_text(new, encoding="utf-8", newline="\n")
    print(f"Dropping {len(folders)} vanilla folders")
    return 0


if __name__ == "__main__":
    sys.exit(main())
