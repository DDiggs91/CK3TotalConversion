# Terrain types

What each kind of land does to travel, battles, people and food. The example has five ordinary kinds of land, two kinds of sea, and one kind of our own: the moor.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/terrain_types/tct_terrain_types.txt` | All eight terrain types |
| `common/province_terrain/tct_province_terrain.txt` | Which province has which. Written by `tools/map/make_map.py`. |
| `common/modifier_definition_formats/tct_moor_formats.txt` | How the game writes the modifiers it makes for the moor |
| `gfx/interface/icons/terrain_types/`, `gfx/interface/illustrations/terrain_types/` | The moor's icon and picture. The same script draws them. |

## How it fits together

- **The game finds a terrain's icon and picture by its ID.** That is why the ordinary kinds keep vanilla's IDs, and why a new kind needs two pictures.
- **Each terrain makes its own modifiers,** such as `tct_moor_advantage`. They need a format and a text.
- `province_size_baseline_add` adds to the population a province has room for. In our world the current population still shows as 0, and we have not found out why.
- The ground you see on the map is separate. `GROUND` in `tools/map/make_map.py` picks a texture for each terrain.

## Make your own

1. Copy `tct_moor` and give it a new ID.
2. Add its name, formats and texts. Copy the moor's.
3. Add its two pictures: 60 x 60 for the icon and 1200 x 600 for the picture.
4. Use it in `LAYOUT` and add it to `GROUND` in `tools/map/make_map.py`, then run that script. See [Map](map.md).

## Vanilla parts we removed

Vanilla's other terrains, such as jungle and taiga, are gone. Its scripts for event backgrounds and illustrations still name them, so the game may report that in its log.

## Test

- `tct_map_terrain_is_set` in `mod/tests/tct_tests.txt`: a province is a moor
