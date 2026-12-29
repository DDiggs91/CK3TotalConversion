#!/usr/bin/env python3
"""Draw the template's example continent and write its map files into mod/.

  make_map.py                  write the files
  make_map.py --preview FILE   also save a picture of the provinces and terrain

This is the script that made our map, not a general map generator. To change the
map, edit the layout below and run it again. It always gives the same result.
Rows of LAYOUT set the province numbers, which must match common/landed_titles.

Needs vanilla/game, and: pip install -r tools/map/requirements.txt
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
VANILLA = REPO / "vanilla/game"
BOM = "\ufeff"

WIDTH, HEIGHT = 2048, 1024
SEED = 7

# County, position of its centre, and the terrain of each barony (county capital first).
LAYOUT = [
    ("c_tct_frost", (430, 330), ("plains", "tct_moor", "hills")),
    ("c_tct_pine", (690, 245), ("forest", "forest", "forest")),
    ("c_tct_harbour", (950, 235), ("plains", "plains", "forest")),
    ("c_tct_ridge", (1200, 290), ("hills", "mountains", "plains")),
    ("c_tct_marsh", (440, 610), ("tct_moor", "plains", "forest")),
    ("c_tct_field", (690, 750), ("plains", "plains", "plains")),
    ("c_tct_river", (950, 760), ("plains", "plains", "plains")),
    ("c_tct_vale", (1190, 690), ("plains", "hills", "forest")),
    ("c_tct_lake", (1390, 395), ("plains", "forest", "hills")),
    ("c_tct_steppe", (1620, 400), ("plains", "plains", "desert")),
    ("c_tct_dune", (1620, 640), ("desert", "desert", "desert")),
    ("c_tct_coast", (1390, 720), ("plains", "desert", "hills")),
]
SEAS = [
    ("tct_north_west_sea", (350, 60)), ("tct_north_sea", (1000, 50)), ("tct_north_east_sea", (1700, 60)),
    ("tct_east_sea", (1980, 512)), ("tct_south_east_sea", (1700, 970)), ("tct_south_sea", (1000, 980)),
    ("tct_south_west_sea", (350, 970)), ("tct_west_sea", (70, 512)),
]  # fmt: skip
LAKE = ((1500, 540), 42)  # centre, radius
RIDGE = ((560, 480), (1090, 490), 30)  # one end, other end, half its width
RIVER = [(905, 520), (890, 580), (865, 640), (840, 710), (815, 780), (830, 860), (820, 1000)]

# Heights are 0-65535 for 0-50 map units. The sea surface is at 3 (WATERLEVEL in common/defines).
SEA_LEVEL = 65535 * 3 // 50
SHORE, SHALLOWS = SEA_LEVEL + 300, SEA_LEVEL - 500  # Nothing in between, so the coast is clear
ROUGHNESS = {"mountains": 14000, "hills": 5000, "desert": 1500, "forest": 1500}
RIDGE_HEIGHT = 24000
CLOUD_EDGE = 40  # How far the clouds around the map reach into it, in pixels

# Ground textures for each terrain, by their id in vanilla's gfx/map/terrain/materials.settings.
GROUND = {
    "plains": "plains_01", "hills": "hills_01", "forest": "forest_leaf_01", "tct_moor": "wetlands_02",
    "desert": "desert_01", "mountains": "central_mountain", "beach": "beach_02",
}  # fmt: skip

# Vanilla files that place things at fixed spots on vanilla's map. We blank them.
PLACED_OBJECTS = [
    "animals", "audio_emitters", "bridges", "changan_building", "cliffs_coastline", "docks",
    "env_effects", "great_wall_china", "great_wall_china_gate", "lakes", "paris_building",
    "special", "venezia_building",
]  # fmt: skip

# Files of map positions the game looks up by province: name, layer, whether it rests on the
# water surface, whether seas and lakes need one too, and how far it stands from the centre.
LOCATORS = {
    "building_locators": ("buildings", "building_layer", "yes", False, (0, 0)),
    "special_building_locators": ("special_building", "building_layer", "yes", False, (-9, 5)),
    "entrepot_locators": ("entrepot", "building_layer", "yes", False, (9, 5)),
    "activities": ("activities", "activities_layer", "no", False, (0, 10)),
    "siege_locators": ("siege", "unit_layer", "no", False, (-6, -5)),
    "combat_locators": ("combat", "unit_layer", "yes", True, (0, -9)),
    "stack_locators": ("unit_stack", "unit_layer", "yes", True, (6, -5)),
    "player_stack_locators": ("unit_stack_player_owned", "unit_layer", "yes", True, (6, -5)),
    "other_stack_locators": ("unit_stack_other_owner", "unit_layer", "yes", True, (11, -3)),
}


def noise(rng: np.random.Generator, cell: int) -> np.ndarray:
    """Smooth noise from -1 to 1 whose bumps are about `cell` pixels wide."""
    grid = rng.random((HEIGHT // cell + 4, WIDTH // cell + 4)).astype(np.float32) * 2 - 1
    size = (grid.shape[1] * cell, grid.shape[0] * cell)
    return np.array(Image.fromarray(grid).resize(size, Image.Resampling.BICUBIC))[:HEIGHT, :WIDTH]


def nearest(points: list, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.argmin([(x - px) ** 2 + (y - py) ** 2 for px, py in points], axis=0)


def largest_part(mask: np.ndarray) -> np.ndarray:
    parts, _ = ndimage.label(mask)
    return parts == np.argmax(np.bincount(parts[mask]))


def join_fragments(regions: np.ndarray, area: np.ndarray) -> np.ndarray:
    """Give stray pieces of each region to a neighbour, so every region is in one piece."""
    keep = np.zeros_like(area)
    for region in np.unique(regions[area]):
        keep |= largest_part((regions == region) & area)
    closest = ndimage.distance_transform_edt(~keep, return_distances=False, return_indices=True)
    return np.where(area, regions[tuple(closest)], regions)


def split_county(mask: np.ndarray, centre: tuple, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Divide a county into three baronies of similar size."""
    px, py = x[mask], y[mask]
    points = [(centre[0] + 60 * np.cos(a), centre[1] + 60 * np.sin(a)) for a in (0.5, 2.6, 4.7)]
    for _ in range(30):
        group = nearest(points, px, py)
        points = [(px[group == i].mean(), py[group == i].mean()) for i in range(3)]
    return nearest(points, px, py)


def river_pixels() -> list[tuple[int, int]]:
    """The river as steps to one of the four neighbouring pixels, with no diagonals.

    Keep each stretch of RIVER steep: at least 2 down for 1 across. Vanilla's
    rivers need not be, but ck3-tiger wrongly reports ones that step sideways on
    two rows in a row.
    """
    path = [RIVER[0]]
    for start, end in zip(RIVER, RIVER[1:]):
        steps = max(abs(end[0] - start[0]), abs(end[1] - start[1]))
        for step in range(1, steps + 1):
            x = round(start[0] + (end[0] - start[0]) * step / steps)
            y = round(start[1] + (end[1] - start[1]) * step / steps)
            if x != path[-1][0] and y != path[-1][1]:
                path.append((x, path[-1][1]))
            if (x, y) != path[-1]:
                path.append((x, y))
    return path


def draw():
    rng = np.random.default_rng(SEED)
    y, x = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    wobble_x = 22 * noise(rng, 64) + 7 * noise(rng, 16)
    wobble_y = 22 * noise(rng, 64) + 7 * noise(rng, 16)
    wx, wy = x + wobble_x, y + wobble_y

    distance = np.sqrt(((wx - 1020) / 850) ** 2 + ((wy - 495) / 405) ** 2)
    land = largest_part(distance + 0.16 * noise(rng, 128) + 0.05 * noise(rng, 32) < 1)
    land = ndimage.binary_fill_holes(land)

    (lx, ly), radius = LAKE
    lake = np.hypot(wx - lx, (wy - ly) * 1.3) < radius
    (x1, y1), (x2, y2), half_width = RIDGE
    along = np.clip((wx - x1) / (x2 - x1), 0, 1)
    ridge = np.hypot(wx - (x1 + along * (x2 - x1)), wy - (y1 + along * (y2 - y1))) < half_width
    lake, ridge = largest_part(lake & land), largest_part(ridge & land)

    settled = land & ~lake & ~ridge
    county = join_fragments(nearest([centre for _, centre, _ in LAYOUT], wx, wy), settled)
    provinces = np.zeros((HEIGHT, WIDTH), dtype=np.int32)
    for index, (_, centre, _) in enumerate(LAYOUT):
        mask = settled & (county == index)
        provinces[mask] = 1 + index * 3 + split_county(mask, centre, wx, wy)
    provinces = join_fragments(provinces, settled)

    first_sea = len(LAYOUT) * 3 + 1
    seas = join_fragments(nearest([centre for _, centre in SEAS], wx, wy), ~land)
    provinces[~land] = first_sea + seas[~land]
    provinces[lake] = first_sea + len(SEAS)
    provinces[ridge] = first_sea + len(SEAS) + 1

    # Heights: rise gently from the coast, with rougher ground in hills and mountains.
    rough = np.zeros((HEIGHT, WIDTH), dtype=np.float32)
    terrains = [terrain for _, _, three in LAYOUT for terrain in three]
    for number, terrain in enumerate(terrains, 1):
        rough[provinces == number] = ROUGHNESS.get(terrain, 500)
    rough[ridge] = RIDGE_HEIGHT
    rough = ndimage.gaussian_filter(rough, 14)
    water = ~land | lake
    from_water = ndimage.distance_transform_edt(~water)
    from_shore = ndimage.distance_transform_edt(water)
    bumps = 0.55 + 0.3 * noise(rng, 48) + 0.15 * noise(rng, 20)
    height = SHORE + 1600 * (1 - np.exp(-from_water / 60))
    height += rough * np.clip(bumps, 0, 1) * np.clip(from_water / 40, 0, 1)
    height[water] = (SHALLOWS * np.clip(1 - from_shore / 60, 0, 1))[water]

    # The river cuts a valley that only ever goes down on its way to the sea.
    path = [(px, py) for px, py in river_pixels() if land[py, px]]
    river = np.zeros((HEIGHT, WIDTH), dtype=bool)
    bed = np.zeros((HEIGHT, WIDTH), dtype=np.float32)
    levels = np.minimum.accumulate([height[py, px] for px, py in path])
    levels = np.minimum(levels, np.linspace(SHORE + 2600, SHORE, len(path)))
    for (px, py), level in zip(path, levels):
        river[py, px] = True
        bed[py, px] = level
    to_river, closest = ndimage.distance_transform_edt(~river, return_indices=True)
    bank = np.clip(to_river / 28, 0, 1) ** 2
    height = np.where(water, height, bed[tuple(closest)] * (1 - bank) + height * bank)
    height = np.where(water, np.minimum(height, SHALLOWS), np.maximum(height, SHORE))
    return provinces, terrains, land, lake, ridge, path, height.round().astype(np.uint16)


def province_colours(count: int) -> np.ndarray:
    """A different colour for each province, spread out so neighbours are easy to tell apart."""
    numbers = np.arange(1, count + 1)
    colours = np.stack([numbers * 67 % 251, numbers * 149 % 253, numbers * 211 % 241], axis=1)
    if len({tuple(colour) for colour in colours}) != count:
        sys.exit("Two provinces have the same colour.")
    return colours.astype(np.uint8)


def write_text(path: Path, text: str, bom: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text((BOM if bom else "") + text, encoding="utf-8", newline="\n")


def write_map_data(out: Path, provinces, land, lake, path, height, names: list[str]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    colours = province_colours(len(names))
    Image.fromarray(colours[provinces - 1]).save(out / "provinces.png")
    rows = [
        f"{number};{red};{green};{blue};{name};x;"
        for number, (name, (red, green, blue)) in enumerate(zip(names, colours.tolist()), 1)
    ]
    write_text(out / "definition.csv", "\n".join(["0;0;0;0;x;x;", *rows]) + "\n", bom=False)
    write_text(
        out / "adjacencies.csv",
        "From;To;Type;Through;start_x;start_y;stop_x;stop_y;Comment\n-1;-1;;-1;-1;-1;-1;-1;\n",
        bom=False,
    )

    with Image.open(VANILLA / "map_data/rivers.png") as vanilla_rivers:
        palette = vanilla_rivers.getpalette()
    rivers = np.where(land & ~lake, 255, 254).astype(np.uint8)
    for step, (px, py) in enumerate(path):
        rivers[py, px] = 3 + 4 * step // len(path)  # 3 to 6: it widens on the way down
    rivers[path[0][1], path[0][0]] = 0  # The green pixel marks the source
    image = Image.fromarray(rivers)
    image.putpalette(palette)
    image.save(out / "rivers.png")

    Image.fromarray(height).save(out / "heightmap.png")
    packer = Path(__file__).with_name("pack_heightmap.py")
    for extra in ([], ["--verify"]):
        subprocess.run([sys.executable, str(packer), str(out), *extra], check=True)


def write_terrain(out: Path, terrains: list[str]) -> None:
    lines = ["# Written by tools/map/make_map.py. Provinces not listed here use the defaults."]
    lines += ["default_land = plains", "default_sea = sea", "default_coastal_sea = coastal_sea", ""]
    lines += [f"{number} = {terrain}" for number, terrain in enumerate(terrains, 1)]
    write_text(out / "tct_province_terrain.txt", "\n".join(lines) + "\n")


def marker(number: int, x: int, z: int) -> str:
    return (
        f"\t\t{{\n\t\t\tid={number}\n"
        f"\t\t\tposition={{ {x:.6f} 0.000000 {z:.6f} }}\n"
        "\t\t\trotation={ 0.000000 0.000000 0.000000 1.000000 }\n"
        "\t\t\tscale={ 1.000000 1.000000 1.000000 }\n\t\t}\n"
    )


def write_locators(out: Path, provinces, land_count: int, all_count: int) -> None:
    """Put each marker in open ground: near the point of its province furthest from any border."""
    margin = np.zeros((HEIGHT, WIDTH), dtype=np.float32)
    centres = {}
    for number in range(1, all_count + 1):
        mask = np.pad(provinces == number, 1)  # The edge of the map counts as a border
        depth = ndimage.distance_transform_edt(mask)[1:-1, 1:-1]
        margin = np.maximum(margin, depth)
        row, column = np.unravel_index(np.argmax(depth), depth.shape)
        centres[number] = (int(column), int(row))
    for file, (name, layer, clamp, with_seas, (dx, dy)) in LOCATORS.items():
        blocks = []
        if with_seas:
            # The game looks up army markers for province 0 too, though no such province exists.
            blocks.append(marker(0, 0, 0))
        for number in range(1, (all_count if with_seas else land_count) + 1):
            px, py = centres[number][0] + dx, centres[number][1] - dy
            if provinces[py, px] != number:
                sys.exit(f"The {name} marker for province {number} is outside it.")
            # Map coordinates start at the bottom left, and images at the top left.
            blocks.append(marker(number, px, HEIGHT - 1 - py))
        write_text(
            out / f"{file}.txt",
            f'game_object_locator={{\n\tname="{name}"\n\trender_pass=Map\n'
            f"\tclamp_to_water_level={clamp}\n\tgenerated_content=no\n"
            f'\tlayer="{layer}"\n\tinstances={{\n{"".join(blocks)}\t}}\n}}\n',
        )


def write_graphics(gfx: Path, provinces, terrains, land, lake, ridge, height) -> None:
    objects = gfx / "map_object_data"
    blank = "# Overrides vanilla: these objects stand at fixed places on vanilla's map.\n"
    generated = sorted((VANILLA / "gfx/map/map_object_data/generated").glob("*.txt"))
    for name in PLACED_OBJECTS:
        write_text(objects / f"{name}.txt", blank)
    for file in generated:
        write_text(objects / "generated" / file.name, blank)

    settings = (VANILLA / "gfx/map/terrain/materials.settings").read_text(encoding="utf-8-sig")
    ids = re.findall(r'\bid\s*=\s*"([^"]+)"', re.sub(r"#.*", "", settings))
    ground = np.full((HEIGHT, WIDTH), ids.index(GROUND["beach"]), dtype=np.uint8)
    for number, terrain in enumerate(terrains, 1):
        ground[provinces == number] = ids.index(GROUND[terrain])
    ground[ridge] = ids.index(GROUND["mountains"])
    ground[ndimage.distance_transform_edt(land & ~lake) < 4] = ids.index(GROUND["beach"])
    # Each pixel can mix four textures. We use one: its index first, then 255 for "unused".
    index = np.full((HEIGHT, WIDTH, 4), 255, dtype=np.uint8)
    index[..., 0] = ground
    intensity = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    intensity[..., 0] = 255
    terrain_folder = gfx / "terrain"
    (terrain_folder / "flat_maps").mkdir(parents=True, exist_ok=True)
    (gfx / "water").mkdir(parents=True, exist_ok=True)
    for name, pixels in (("detail_index", index), ("detail_intensity", intensity)):
        # Uncompressed, with rows from the bottom up, like vanilla.
        Image.fromarray(pixels).save(terrain_folder / f"{name}.tga")

    def dds(path: Path, pixels: np.ndarray, kind: str) -> None:
        Image.fromarray(pixels.astype(np.uint8)).save(path, pixel_format=kind)

    # Plain versions of the pictures that vanilla draws in the shape of its own map.
    small = (HEIGHT // 2, WIDTH // 2, 4)
    dds(terrain_folder / "colormap.dds", np.full(small, (128, 128, 128, 255)), "DXT5")
    dds(gfx / "water/watercolor_rgb_waterspec_a.dds", np.full(small, (22, 41, 41, 34)), "DXT5")
    shade = np.where((land & ~lake)[..., None], (150, 141, 118), (120, 124, 112))
    flat = np.dstack([shade, np.full((HEIGHT, WIDTH), 255)])
    dds(terrain_folder / "flat_maps/flatmap.dds", flat, "DXT1")

    # Where the clouds around the map show: white at the edge of the map, black over it.
    # Vanilla's mask has the shape of vanilla's world, and would hide our northern coast.
    x, z = np.meshgrid(np.arange(WIDTH // 2) * 2, np.arange(HEIGHT // 2) * 2)
    to_edge = np.minimum.reduce([x, WIDTH - 2 - x, z, HEIGHT - 2 - z])
    cloud = np.clip(1 - to_edge / CLOUD_EDGE, 0, 1)
    cloud = 255 * cloud * cloud * (3 - 2 * cloud)  # a soft edge
    # Red is the clouds' shadow, green the clouds, and blue the edge of the zoomed-out map.
    (gfx / "surround_map").mkdir(exist_ok=True)
    dds(gfx / "surround_map/surround_mask.dds", np.dstack([cloud * 0.6, cloud, cloud, np.full_like(cloud, 255)]), "DXT1")


def write_terrain_pictures(folder: Path) -> None:
    """Draw the icon and the picture of our own terrain. The game finds both by the terrain's ID."""
    for name, width, height, folds in (("icons", 60, 60, 2), ("illustrations", 1200, 600, 4)):
        x, y = np.meshgrid(np.linspace(0, 1, width), np.linspace(0, 1, height))
        picture = np.dstack([190 - 40 * y, 200 - 30 * y, 215 - 20 * y, np.full_like(x, 255)])  # a grey sky
        for fold in range(folds):
            ridge = 0.35 + 0.6 * fold / folds + 0.05 * np.sin(2 * np.pi * (x * (1.5 + fold * 0.7) + fold * 0.3))
            picture[y > ridge, :3] = np.array([150, 115, 150]) * (1 - 0.18 * fold)  # heather
        if name == "icons":
            picture[(x - 0.5) ** 2 + (y - 0.5) ** 2 > 0.23, 3] = 0  # vanilla's icons are round
        path = folder / name / "terrain_types/tct_moor.dds"
        path.parent.mkdir(parents=True, exist_ok=True)
        image = Image.fromarray(picture.astype(np.uint8))
        image.save(path, **({} if name == "icons" else {"pixel_format": "DXT1"}))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--mod", type=Path, default=REPO / "mod", help="folder to write into")
    parser.add_argument("--preview", type=Path, help="also save a picture of the result here")
    args = parser.parse_args()
    if not VANILLA.is_dir():
        sys.exit("vanilla/game is missing. See the setup steps in README.md.")

    provinces, terrains, land, lake, ridge, path, height = draw()
    names = [
        f"{county.removeprefix('c_')}_{number}" for county, _, _ in LAYOUT for number in (1, 2, 3)
    ]
    names += [name for name, _ in SEAS] + ["tct_lake", "tct_ridge"]
    write_map_data(args.mod / "map_data", provinces, land, lake, path, height, names)
    write_terrain(args.mod / "common/province_terrain", terrains)
    write_terrain_pictures(args.mod / "gfx/interface")
    write_graphics(args.mod / "gfx/map", provinces, terrains, land, lake, ridge, height)
    write_locators(
        args.mod / "gfx/map/map_object_data", provinces, len(terrains), len(terrains) + len(SEAS) + 1
    )

    sizes = np.bincount(provinces.ravel())[1:]
    print(f"{len(names)} provinces. Baronies cover {sizes[: len(terrains)].min()} to "
          f"{sizes[: len(terrains)].max()} pixels.")  # fmt: skip
    if args.preview:
        colours = province_colours(len(names))[provinces - 1]
        for px, py in path:
            colours[py, px] = (255, 255, 255)
        relief = np.sqrt(height / height.max()) * 255
        relief = np.repeat(relief[..., None], 3, axis=2).astype(np.uint8)
        relief[~land | lake] = (40, 70, 120)
        Image.fromarray(np.vstack([colours, relief])).save(args.preview)


if __name__ == "__main__":
    main()
