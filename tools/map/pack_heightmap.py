#!/usr/bin/env python3
"""Turn heightmap.png into the packed files that CK3 reads.

  pack_heightmap.py MAP_DATA           write the packed files next to heightmap.png
  pack_heightmap.py MAP_DATA --verify  unpack the files there and compare them with heightmap.png

The format is described in docs/map-format.md. Needs numpy and pillow:
  pip install -r tools/map/requirements.txt
"""

import argparse
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None  # Vanilla's map is larger than Pillow's safety limit.

BLOCK = 64  # Height map pixels covered by one indirection pixel, in each direction
LEVELS = 5
TILE_SIZES = [BLOCK // 2**level + 1 for level in range(LEVELS)]  # 65, 33, 17, 9, 5
MAX_INDEX = 256  # Tile columns and rows are stored in one byte each
# Vanilla reuses its empty sea tile for seabed that is almost flat, which puts
# a few blocks out by up to 78. The packer here is exact inside each tile.
ALLOWED_ERROR = 100
PACKED_TILES_WIDE = 49  # Width of the packed image in full-size tiles, as in vanilla


def load_heights(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        if not image.mode.startswith("I"):
            sys.exit(f"{path.name} must be a 16-bit greyscale PNG, but its mode is {image.mode}.")
        heights = np.array(image).astype(np.int32)
    if heights.shape[0] % BLOCK or heights.shape[1] % BLOCK:
        sys.exit(f"The width and height of {path.name} must be multiples of {BLOCK}.")
    return heights


def source_tile(heights: np.ndarray, row: int, column: int) -> np.ndarray:
    """The 65x65 pixels for one block. Tiles share an edge with their neighbours."""
    height, width = heights.shape
    rows = np.clip(row * BLOCK - 1 + np.arange(BLOCK + 1), 0, height - 1)
    columns = np.clip(column * BLOCK + np.arange(BLOCK + 1), 0, width - 1)
    return heights[np.ix_(rows, columns)]


def expand(tile: np.ndarray) -> np.ndarray:
    """Stretch a reduced tile back to 65x65 with linear interpolation."""
    points = np.linspace(0, len(tile) - 1, BLOCK + 1)
    low = np.minimum(points.astype(int), len(tile) - 2)
    part = points - low
    rows = tile[low] * (1 - part)[:, None] + tile[low + 1] * part[:, None]
    return rows[:, low] * (1 - part) + rows[:, low + 1] * part


def choose_level(tile: np.ndarray, tolerance: int) -> int:
    for level in range(LEVELS - 1, 0, -1):
        if np.abs(expand(tile[:: 2**level, :: 2**level]) - tile).max() <= tolerance:
            return level
    return 0


# Each side: offset to the neighbouring block, this tile's edge, the neighbour's edge.
SIDES = [
    ((0, 1), np.s_[:, -1], np.s_[:, 0]),
    ((0, -1), np.s_[:, 0], np.s_[:, -1]),
    ((1, 0), np.s_[-1, :], np.s_[0, :]),
    ((-1, 0), np.s_[0, :], np.s_[-1, :]),
]


def coarser_edges(levels: np.ndarray, stored: dict, row: int, column: int):
    """Yield (edge, wanted heights) for each side that touches a coarser tile."""
    level = levels[row, column]
    size = TILE_SIZES[level]
    for (down, right), own_edge, other_edge in SIDES:
        other = row + down, column + right
        if not (0 <= other[0] < levels.shape[0] and 0 <= other[1] < levels.shape[1]):
            continue
        if levels[other] > level:
            edge = stored[other][other_edge]
            points = np.arange(size) / 2 ** (levels[other] - level)
            yield own_edge, np.interp(points, np.arange(len(edge)), edge)


def pack(heights: np.ndarray, tolerance: int):
    blocks_high, blocks_wide = heights.shape[0] // BLOCK, heights.shape[1] // BLOCK
    width = PACKED_TILES_WIDE * TILE_SIZES[0]
    levels = np.zeros((blocks_high, blocks_wide), dtype=int)
    stored: dict[tuple[int, int], np.ndarray] = {}
    for block in np.ndindex(levels.shape):
        tile = source_tile(heights, *block)
        level = levels[block] = choose_level(tile, tolerance)
        stored[block] = tile[:: 2**level, :: 2**level].copy()

    # Line up each edge with its coarser neighbour, or the terrain would show
    # cracks. Coarsest first, because their edges are what the others follow.
    for level in reversed(range(LEVELS - 1)):
        for row, column in np.argwhere(levels == level):
            for edge, wanted in coarser_edges(levels, stored, row, column):
                stored[row, column][edge] = np.rint(wanted)

    tiles: list[list[np.ndarray]] = [[] for _ in range(LEVELS)]
    numbers = np.zeros_like(levels)
    seen: dict[tuple[int, bytes], int] = {}
    for block, tile in stored.items():
        level = levels[block]
        key = (level, tile.tobytes())  # Identical tiles, such as open sea, are stored once.
        if key not in seen:
            seen[key] = len(tiles[level])
            tiles[level].append(tile)
        numbers[block] = seen[key]

    across = [min(width // size, MAX_INDEX) for size in TILE_SIZES]
    rows_used = [-(-len(group) // wide) for group, wide in zip(tiles, across)]
    if max(rows_used) > MAX_INDEX:
        sys.exit("The map has too much detail to pack. Raise --tolerance.")
    offsets = [sum(r * s for r, s in zip(rows_used[:level], TILE_SIZES)) for level in range(LEVELS)]
    packed_height = sum(r * s for r, s in zip(rows_used, TILE_SIZES))

    packed = np.zeros((packed_height, width), dtype=np.uint16)
    for level, group in enumerate(tiles):
        size = TILE_SIZES[level]
        for number, tile in enumerate(group):
            tile_row, tile_column = divmod(number, across[level])
            bottom = packed_height - offsets[level] - tile_row * size  # Rows count up from the bottom.
            packed[bottom - size : bottom, tile_column * size : (tile_column + 1) * size] = tile

    wide = np.array(across)[levels]
    indirection = np.stack([numbers % wide, numbers // wide, 2 ** (LEVELS - 1 - levels), levels], axis=-1)
    return packed, indirection.astype(np.uint8), offsets


def settings_text(heights: np.ndarray, indirection: np.ndarray, offsets: list[int]) -> str:
    """The .heightmap file. The empty tile is the most used one, normally open sea."""
    smallest = indirection[indirection[..., 3] == LEVELS - 1]
    empty = (0, 0)
    if len(smallest):
        pairs, counts = np.unique(smallest[:, :2], axis=0, return_counts=True)
        empty = pairs[counts.argmax()]
    offset_text = " ".join(f"{{ 0 {offset} }}" for offset in offsets)
    return (
        'heightmap_file="map_data/packed_heightmap.png"\n'
        'indirection_file="map_data/indirection_heightmap.png"\n'
        f"original_heightmap_size={{ {heights.shape[1]} {heights.shape[0]} }}\n"
        f"tile_size={TILE_SIZES[0]}\n"
        "should_wrap_x=no\n"
        f"level_offsets={{ {offset_text} }}\n"
        f"max_compress_level={LEVELS - 1}\n"
        f"empty_tile_offset={{ {empty[0]} {empty[1]} }}\n"
    )


def verify(folder: Path, heights: np.ndarray) -> int:
    with Image.open(folder / "packed_heightmap.png") as image:
        packed = np.array(image).astype(np.int32)
    with Image.open(folder / "indirection_heightmap.png") as image:
        indirection = np.array(image)
    text = (folder / "heightmap.heightmap").read_text(encoding="utf-8-sig")
    offset_text = text.split("level_offsets=")[1].splitlines()[0]
    offsets = [int(y) for _, y in re.findall(r"\{ (\d+) (\d+) \}", offset_text)]
    expected = (heights.shape[0] // BLOCK, heights.shape[1] // BLOCK)
    if indirection.shape[:2] != expected:
        sys.exit(f"indirection_heightmap.png should be {expected[1]}x{expected[0]} for this height map.")

    levels = indirection[..., 3].astype(int)
    stored = {}
    for block in np.ndindex(levels.shape):
        tile_column, tile_row = (int(v) for v in indirection[block][:2])
        size = TILE_SIZES[levels[block]]
        bottom = packed.shape[0] - offsets[levels[block]] - tile_row * size
        stored[block] = packed[bottom - size : bottom, tile_column * size : (tile_column + 1) * size]

    inside = crack = 0
    for block, tile in stored.items():
        step = 2 ** levels[block]
        source = source_tile(heights, *block)[::step, ::step]
        inside = max(inside, np.abs(tile - source)[1:-1, 1:-1].max())
        for edge, wanted in coarser_edges(levels, stored, *block):
            crack = max(crack, np.abs(tile[edge] - wanted).max())
    print(f"Largest difference from heightmap.png inside a tile: {inside}")
    print(f"Largest gap between neighbouring tiles: {crack:.1f}")
    good = inside <= ALLOWED_ERROR and crack <= ALLOWED_ERROR
    print("OK" if good else "The packed files do not match heightmap.png.")
    return 0 if good else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="folder that holds heightmap.png")
    parser.add_argument("--verify", action="store_true", help="check existing packed files instead of writing them")
    parser.add_argument("--tolerance", type=int, default=20, help="largest height error allowed (default 20 of 65535)")
    options = parser.parse_args()

    heights = load_heights(options.folder / "heightmap.png")
    if not options.verify:
        packed, indirection, offsets = pack(heights, options.tolerance)
        Image.fromarray(packed).save(options.folder / "packed_heightmap.png")
        Image.fromarray(indirection, "RGBA").save(options.folder / "indirection_heightmap.png")
        (options.folder / "heightmap.heightmap").write_text(
            settings_text(heights, indirection, offsets), encoding="utf-8-sig"
        )
        print(f"Packed {heights.shape[1]}x{heights.shape[0]} into {packed.shape[1]}x{packed.shape[0]}.")
    return verify(options.folder, heights)


if __name__ == "__main__":
    sys.exit(main())
