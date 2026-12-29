#!/usr/bin/env python3
"""Check that the map's files agree with each other. ck3-tiger does not look at most of this.

  check_map.py               check mod/
  check_map.py --mod FOLDER  check another mod folder

Needs: pip install -r tools/map/requirements.txt
Exit codes: 0 = all passed, 1 = problems found.
"""

import argparse
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
SMALLEST = 500  # Pixels. A smaller province leaves no room for its buildings and armies
WATER_LEVEL = 65535 * 3 / 50  # WATERLEVEL and WORLD_EXTENTS_Y in common/defines
RIVER_COLOURS = 16  # Palette numbers below this are river pixels
CROSS = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]])
LAND_LOCATORS = (
    "building_locators", "special_building_locators", "entrepot_locators", "activities", "siege_locators",
)  # fmt: skip
UNIT_LOCATORS = ("combat_locators", "stack_locators", "player_stack_locators", "other_stack_locators")


def script(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def folder_script(folder: Path) -> str:
    return "\n".join(script(path) for path in sorted(folder.rglob("*.txt")))


def province_lists(text: str) -> dict[str, set[int]]:
    lists: dict[str, set[int]] = {}
    for key, kind, body in re.findall(r"(\w+)\s*=\s*(RANGE|LIST)\s*\{([^}]*)\}", text):
        numbers = [int(n) for n in body.split()]
        found = range(numbers[0], numbers[1] + 1) if kind == "RANGE" else numbers
        lists.setdefault(key, set()).update(found)
    return lists


def top_level_blocks(text: str) -> dict[str, str]:
    """Each `name = { ... }` that starts at the beginning of a line."""
    return dict(re.findall(r"^([\w-]+)\s*=\s*\{(.*?)^\}", text, re.M | re.S))


def check_holdings(mod: Path) -> list[str]:
    """Every holding needs a primary district, and that district a primary building."""
    districts = top_level_blocks(folder_script(mod / "common/districts"))
    buildings = top_level_blocks(folder_script(mod / "common/buildings"))
    problems = []
    for holding, body in top_level_blocks(folder_script(mod / "common/holdings")).items():
        primary = re.search(r"primary_district\s*=\s*(\w+)", body)
        listed = re.search(r"\bdistricts\s*=\s*\{([^}]*)\}", body)
        for name in ([primary[1]] if primary else []) + (listed[1].split() if listed else []):
            if name not in districts:
                problems.append(f"{holding}: district {name} does not exist")
        if not primary:
            problems.append(f"{holding}: has no primary_district")
    for district, body in districts.items():
        primary = re.search(r"primary_building\s*=\s*(\w+)", body)
        if not primary or primary[1] not in buildings:
            problems.append(f"{district}: its primary_building is missing")
    return problems


def check_map(mod: Path) -> list[str]:
    problems = []
    data = mod / "map_data"
    colours = {}
    for line in (data / "definition.csv").read_text(encoding="utf-8-sig").splitlines():
        parts = line.split(";")
        if parts[0].isdigit() and parts[0] != "0":
            colour = tuple(int(part) for part in parts[1:4])
            if colour in colours:
                problems.append(f"definition.csv: {parts[0]} and {colours[colour]} have the same colour")
            colours[colour] = int(parts[0])
    numbers = set(colours.values())
    if numbers != set(range(1, len(numbers) + 1)):
        problems.append("definition.csv: province numbers must count up from 1 with no gaps")

    pixels = np.array(Image.open(data / "provinces.png").convert("RGB")).astype(np.int64)
    packed = pixels @ np.array([65536, 256, 1])
    provinces = np.zeros(packed.shape, dtype=np.int64)
    for (red, green, blue), number in colours.items():
        provinces[packed == red * 65536 + green * 256 + blue] = number
    height, width = provinces.shape
    if (provinces == 0).any():
        problems.append(f"provinces.png: {(provinces == 0).sum()} pixels have a colour not in definition.csv")
    for number in sorted(numbers):
        mask = provinces == number
        if mask.sum() < SMALLEST:
            problems.append(f"province {number}: only {mask.sum()} pixels")
        elif ndimage.label(mask)[1] > 1:
            problems.append(f"province {number}: is in more than one piece")

    lists = province_lists(script(data / "default.map"))
    water = set().union(*(lists.get(k, set()) for k in ("sea_zones", "lakes", "river_provinces", "impassable_seas")))
    blocked = lists.get("impassable_mountains", set())
    baronies = [int(n) for n in re.findall(r"\bprovince\s*=\s*(\d+)", folder_script(mod / "common/landed_titles"))]
    if len(baronies) != len(set(baronies)):
        problems.append("landed_titles: two baronies use the same province")
    if set(baronies) != numbers - water - blocked:
        wrong = sorted(set(baronies) ^ (numbers - water - blocked))
        problems.append(f"provinces {wrong}: must be a barony, or be listed in default.map, but not both")

    defines = folder_script(mod / "common/defines")
    for axis, size in (("X", width), ("Z", height)):
        if not re.search(rf"WORLD_EXTENTS_{axis}\s*=\s*{size - 1}\b", defines):
            problems.append(f"common/defines: WORLD_EXTENTS_{axis} must be {size - 1}")

    is_water = np.isin(provinces, sorted(water))
    heights = np.array(Image.open(data / "heightmap.png")).astype(np.int64)
    step = heights.shape[0] // height
    heights = heights[::step, ::step]
    if heights.shape != provinces.shape:
        problems.append("heightmap.png: must be the size of provinces.png, or a whole number of times larger")
    else:
        if (heights[~is_water] <= WATER_LEVEL).any():
            problems.append("heightmap.png: some land is under water")
        if (heights[is_water] >= WATER_LEVEL).any():
            problems.append("heightmap.png: some sea or lake is above water")

    rivers = np.array(Image.open(data / "rivers.png"))
    if rivers.shape != provinces.shape:
        problems.append("rivers.png: must be a palette image the size of provinces.png")
    else:
        river = rivers < RIVER_COLOURS
        parts, count = ndimage.label(river)
        for part in range(1, count + 1):
            if ((rivers == 0) & (parts == part)).sum() != 1:
                problems.append(f"rivers.png: river {part} must have one green pixel, and no diagonal steps")
        neighbours = ndimage.convolve(river.astype(int), CROSS, mode="constant")
        if (neighbours[river] > 3).any():
            problems.append("rivers.png: a river is more than one pixel wide")

    objects = mod / "gfx/map/map_object_data"
    for name in LAND_LOCATORS + UNIT_LOCATORS:
        text = script(objects / f"{name}.txt")
        found = {}
        for number, x, z in re.findall(r"id=(\d+)\s*position=\{\s*(\S+)\s+\S+\s+(\S+)", text):
            found[int(number)] = (int(float(x)), height - 1 - int(float(z)))
        wanted = set(baronies) if name in LAND_LOCATORS else numbers - blocked
        if wanted - set(found):
            problems.append(f"{name}.txt: no position for provinces {sorted(wanted - set(found))}")
        found.pop(0, None)  # The game wants a marker for province 0, which is not on the map
        for number, (x, y) in found.items():
            if not (0 <= x < width and 0 <= y < height) or provinces[y, x] != number:
                problems.append(f"{name}.txt: the position of province {number} is outside it")
    for name in ("detail_index", "detail_intensity"):
        with Image.open(mod / f"gfx/map/terrain/{name}.tga") as image:
            if image.size != (width, height):
                problems.append(f"{name}.tga: must be the size of provinces.png")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mod", type=Path, default=REPO / "mod", help="mod folder to check")
    mod = parser.parse_args().mod
    problems = check_map(mod) + check_holdings(mod)
    print("\n".join(problems) if problems else "The map files agree with each other.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
