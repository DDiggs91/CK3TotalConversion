#!/usr/bin/env python3
"""Copy the game's text files from vanilla/ to fast storage in the container.

vanilla/ sits on the Windows drive, where reading thousands of small files is
slow. The copy makes check.py and searches much faster. Text and map files are
copied whole. For art and sound only the first bytes are kept: enough for
ck3-tiger to see that a file exists and what format it has.

Run it again after replacing vanilla/ with a newer game version.
"""

import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VANILLA = REPO / "vanilla"
CACHE = Path(os.environ.get("CK3_CACHE", Path.home() / ".cache/ck3-vanilla"))
FOLDERS = ("game", "clausewitz", "jomini")
VERSION_FILES = ("launcher/launcher-settings.json", "titus_rev.txt", "clausewitz_rev.txt")
WHOLE_SUFFIXES = {
    ".asset", ".csv", ".font", ".gui", ".heightmap", ".info", ".json", ".lookup",
    ".map", ".md", ".settings", ".shortcuts", ".txt", ".yml",
}  # fmt: skip
HEADER_BYTES = 256
WORKERS = 32


def version_stamp() -> str:
    """Identify the game version in vanilla/, from whichever files are there."""
    parts = []
    for name in VERSION_FILES:
        path = VANILLA / name
        parts.append(f"{name}\n{path.read_text(encoding='utf-8-sig') if path.is_file() else 'missing'}")
    return "\n".join(parts)


def cache_is_current() -> bool:
    stamp = CACHE / "stamp"
    return stamp.is_file() and stamp.read_text(encoding="utf-8") == version_stamp()


def copy_file(source: str, target: str, whole: bool) -> None:
    if whole:
        shutil.copyfile(source, target)
        return
    with open(source, "rb") as reader, open(target, "wb") as writer:
        writer.write(reader.read(HEADER_BYTES))


def main() -> int:
    missing = [name for name in FOLDERS if not (VANILLA / name).is_dir()]
    if missing:
        print(f"Missing from vanilla/: {', '.join(missing)}. See README.md.", file=sys.stderr)
        return 1

    started = time.monotonic()
    building = CACHE.with_name(CACHE.name + ".new")
    shutil.rmtree(building, ignore_errors=True)

    def scan(folder: str) -> tuple[list[str], list[str]]:
        with os.scandir(VANILLA / folder) as entries:
            found = [(f"{folder}/{entry.name}", entry.is_dir()) for entry in entries]
        return [p for p, is_dir in found if is_dir], [p for p, is_dir in found if not is_dir]

    def copy(path: str) -> None:
        whole = Path(path).suffix.lower() in WHOLE_SUFFIXES or path.startswith("game/map_data/")
        copy_file(f"{VANILLA}/{path}", f"{building}/{path}", whole)

    count = 0
    with ThreadPoolExecutor(WORKERS) as pool:
        level = list(FOLDERS)
        while level:
            for folder in level:
                (building / folder).mkdir(parents=True)
            files, deeper = [], []
            for folders, names in pool.map(scan, level):
                deeper += folders
                files += names
            count += len(list(pool.map(copy, files)))
            level = deeper

    (building / "stamp").write_text(version_stamp(), encoding="utf-8")
    shutil.rmtree(CACHE, ignore_errors=True)
    building.rename(CACHE)
    print(f"Copied {count} files to {CACHE} in {time.monotonic() - started:.0f} seconds.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
