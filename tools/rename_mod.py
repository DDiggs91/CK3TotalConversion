#!/usr/bin/env python3
"""Give the template your own prefix and name, once, when you start your mod.

  rename_mod.py abc "My Mod"             show what would change
  rename_mod.py abc "My Mod" --apply     do it

It changes the prefix "tct" to yours in file names and in text, throughout
mod/, docs/, tests/ and tools/, and the mod's name in descriptor.mod. In
bridge/ it changes only the README. The bridge keeps its own file name,
tct_template.mod. Commit your work first, so that you can undo it with git.

Exit codes: 0 = done, 1 = refused.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FOLDERS = ("mod", "docs", "tests", "tools")
FILES = ("CLAUDE.md", "README.md", "PLAN.md", "bridge/README.md")
OLD = "tct"
# Also inside names, as in k_tct_north, and in the character IDs, as in tct0001.
TOKEN = re.compile(r"(?<![A-Za-z0-9])%s(?![A-Za-z]|_template\b)" % OLD)


def files_to_change(repo: Path) -> list[Path]:
    found = [repo / name for name in FILES if (repo / name).is_file()]
    for folder in FOLDERS:
        found += [p for p in sorted((repo / folder).rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
    return [p for p in found if p != Path(__file__).resolve()]


def rename_text(data: bytes, prefix: str) -> bytes | None:
    """Return the changed file, or None if nothing changes or it is not text."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if "\0" in text:
        return None
    new = TOKEN.sub(prefix, text)
    return new.encode("utf-8") if new != text else None


def has_uncommitted_work(repo: Path) -> bool:
    command = ["git", "-c", "safe.directory=*", "status", "--porcelain"]
    result = subprocess.run(command, cwd=repo, capture_output=True, text=True)
    return result.returncode != 0 or bool(result.stdout.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("prefix", help="2 to 6 small letters, such as abc")
    parser.add_argument("name", help="the name players see")
    parser.add_argument("--apply", action="store_true", help="make the changes")
    parser.add_argument("--repo", type=Path, default=REPO, help=argparse.SUPPRESS)
    options = parser.parse_args()
    repo = options.repo.resolve()
    if not re.fullmatch(r"[a-z]{2,6}", options.prefix) or options.prefix == OLD:
        parser.error("the prefix must be 2 to 6 small letters, and not 'tct'")
    # The bridge accepts only these characters in the name.
    if not re.fullmatch(r"[A-Za-z0-9 ._-]{1,80}", options.name):
        parser.error("the name can hold letters, digits, spaces, dots, dashes and underscores, up to 80 in all")
    if options.apply and has_uncommitted_work(repo):
        print("There are uncommitted changes. Commit them first, so that you can undo this.", file=sys.stderr)
        return 1

    texts = renames = 0
    for path in files_to_change(repo):
        data = path.read_bytes()
        new = rename_text(data, options.prefix)
        if path == repo / "mod/descriptor.mod":
            text = (new or data).decode("utf-8")
            new = re.sub(r'^name="[^"]*"', f'name="{options.name}"', text, flags=re.M).encode("utf-8")
        target = path.with_name(TOKEN.sub(options.prefix, path.name))
        texts += new is not None
        renames += target != path
        if options.apply:
            if new is not None:
                path.write_bytes(new)
            if target != path:
                path.rename(target)
    print(f"{'Changed' if options.apply else 'Would change'} the text of {texts} files and the names of {renames}")
    if not options.apply:
        print("Nothing has been changed yet. Add --apply to do it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
