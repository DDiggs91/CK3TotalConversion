#!/usr/bin/env python3
"""Check the mod against our conventions, then run ck3-tiger on it.

Exit codes: 0 = all passed, 1 = problems found, 2 = some checks could not run.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cache_vanilla
from check_content import check_content
from check_scripted_tests import as_scripted_effects

REPO = Path(__file__).resolve().parent.parent
VANILLA = REPO / "vanilla"
# ck3-tiger reads the two engine folders as well as the game folder.
VANILLA_FOLDERS = ("game", "clausewitz", "jomini")
TIGER_ROOT = Path(os.environ.get("TIGER_ROOT", Path.home() / ".local/share/ck3-tiger"))
TIGER = TIGER_ROOT / "bin/ck3-tiger"

BOM = b"\xef\xbb\xbf"
BOM_SUFFIXES = {".txt", ".yml", ".gui", ".map"}
PREFIX = "tct_"
OVERRIDE_HEADER = "# Overrides vanilla:"
FREE_NAME_FOLDERS = {"map_data", "gfx"}
# Reports at these severities fail the check. Tiger's lower ones are style advice.
FAILING_SEVERITIES = {"warning", "error", "fatal"}


def check_conventions(mod: Path) -> list[str]:
    problems = []
    for path in sorted(p for p in mod.rglob("*") if p.is_file()):
        rel = path.relative_to(mod)
        if rel.as_posix() == "descriptor.mod":
            continue
        data = path.read_bytes()
        text = data.decode("utf-8-sig", errors="replace")
        first_line = text.partition("\n")[0].strip()

        if path.suffix in BOM_SUFFIXES and not data.startswith(BOM):
            problems.append(f"{rel}: must be UTF-8 with a byte order mark (BOM)")

        if rel.parts[0] == "localization" and path.suffix == ".yml":
            if not path.stem.endswith("_l_english"):
                problems.append(f"{rel}: file name must end in _l_english.yml")
            if first_line != "l_english:":
                problems.append(f"{rel}: first line must be 'l_english:'")

        if rel.parts[0] in FREE_NAME_FOLDERS or path.name.startswith(PREFIX):
            continue
        if not first_line.startswith(OVERRIDE_HEADER):
            problems.append(
                f"{rel}: name must start with '{PREFIX}', or the first line must be "
                f"'{OVERRIDE_HEADER} <reason>'"
            )
        elif (VANILLA / "game").is_dir() and not (VANILLA / "game" / rel).is_file():
            problems.append(f"{rel}: says it overrides vanilla, but vanilla has no such file")
    return problems


def run_tiger(mod: Path, vanilla: Path) -> list[str]:
    result = subprocess.run(
        [TIGER, "--json", "--game", vanilla, "--config", REPO / "tools/ck3-tiger.conf", mod],
        capture_output=True,
        text=True,
    )
    try:
        reports = json.loads(result.stdout)
    except json.JSONDecodeError:
        output = (result.stderr or result.stdout).strip()
        return [f"ck3-tiger did not give a readable result (exit {result.returncode}): {output}"]
    problems = []
    for report in reports:
        if report["severity"] in FAILING_SEVERITIES:
            place = report["locations"][0]
            where = f"{place['path']}:{place['linenr'] or 1}"
            problems.append(f"{where}: {report['severity']}({report['key']}): {report['message']}")
    return problems


def run_tiger_with_tests(mod: Path, vanilla: Path) -> list[str]:
    """Run ck3-tiger on a copy of the mod that also has the scripted tests as effects."""
    tests = sorted((mod / "tests").glob("*.txt"))
    if not tests:
        return run_tiger(mod, vanilla)
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "mod"
        shutil.copytree(mod, copy)
        effects = copy / "common/scripted_effects"
        effects.mkdir(parents=True, exist_ok=True)
        for test in tests:
            text = as_scripted_effects(test.read_text(encoding="utf-8-sig"))
            (effects / f"scripted_test_{test.name}").write_text(text, encoding="utf-8-sig")
        problems = run_tiger(copy, vanilla)
    copied = "common/scripted_effects/scripted_test_"
    return [
        problem.replace(copied, "tests/")
        for problem in problems
        # Rewriting a test changes its layout, which sets off this style warning.
        if not (problem.startswith(copied) and "(brace-placement)" in problem)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mod", type=Path, default=REPO / "mod", help="mod folder to check")
    parser.add_argument("--conventions-only", action="store_true", help="skip ck3-tiger; needs no game files")
    options = parser.parse_args()
    mod = options.mod.resolve()
    if not (mod / "descriptor.mod").is_file():
        parser.error(f"no descriptor.mod in {mod}")

    failed = incomplete = False

    def report(name: str, problems: list[str]) -> None:
        nonlocal failed
        failed = failed or bool(problems)
        print(f"{name}: {f'{len(problems)} problem(s)' if problems else 'ok'}")
        for problem in problems:
            print(f"  {problem}")

    report("conventions", check_conventions(mod))
    report("content", check_content(mod))
    if options.conventions_only:
        return 1 if failed else 0

    missing = [f"vanilla/{name}" for name in VANILLA_FOLDERS if not (VANILLA / name).is_dir()]
    if missing:
        incomplete = True
        print(f"ck3-tiger: NOT RUN, missing {', '.join(missing)} (see README.md)")
    elif not TIGER.is_file():
        incomplete = True
        print("ck3-tiger: NOT RUN, run tools/install_tiger.sh first")
    else:
        vanilla = VANILLA
        if cache_vanilla.cache_is_current():
            vanilla = cache_vanilla.CACHE
        else:
            print("Reading vanilla/ directly, which is slow. Run tools/cache_vanilla.py to speed this up.")
        report("ck3-tiger", run_tiger_with_tests(mod, vanilla))

    return 1 if failed else 2 if incomplete else 0


if __name__ == "__main__":
    sys.exit(main())
