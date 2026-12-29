# Map

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

The example world is one continent with 36 baronies, 8 sea zones, a lake, a river and an impassable mountain ridge. Three kingdoms of four counties each make up one empire.

## Files

| File in `mod/` | What it does | Made by |
|---|---|---|
| `map_data/provinces.png`, `definition.csv` | The shape and number of each province | Script |
| `map_data/heightmap.png` and the packed height files | The terrain | Script |
| `map_data/rivers.png` | The river | Script |
| `map_data/default.map` | Which provinces are sea, lake or impassable | Hand |
| `map_data/climate.txt`, `island_region.txt`, `geographical_regions/` | Winters, islands and building styles | Hand |
| `common/province_terrain/` | The terrain type of each barony | Script |
| `common/landed_titles/` | Which titles own which provinces | Hand |
| `common/defines/` | The size of the map, and where the camera starts | Hand |
| `gfx/map/terrain/`, `gfx/map/water/` | Ground textures, and plain colour maps | Script |
| `gfx/map/surround_map/` | Where the clouds around the map begin | Script |
| `gfx/map/map_object_data/` | Where buildings and armies stand. Blank files remove vanilla's trees, bridges and other objects. | Script |

"Script" means `tools/map/make_map.py`, which overwrites these files each time it runs.

## Change the map

1. Edit the values at the top of `tools/map/make_map.py`: county centres, terrain, seas, the lake, the ridge and the river.
2. Run it, and look at the picture it saves:

   ```bash
   pip install -r tools/map/requirements.txt
   python3 tools/map/make_map.py --preview /tmp/map.png
   ```

3. If you added or removed provinces, the numbers have moved. Update these to match: `default.map`, `climate.txt`, and the baronies in `common/landed_titles/tct_landed_titles.txt`.
4. If you changed the map's size, update `common/defines/` too.
5. Run `python3 tools/check.py`.

You can also stop using the script and paint the images by hand. After editing `heightmap.png`, run `tools/map/pack_heightmap.py mod/map_data`, because the game reads the packed files.

## Rules that are easy to break

- Every pixel's colour in `provinces.png` must be listed in `definition.csv`. Save it without smoothing or compression that changes colours.
- Rivers are one pixel wide, never move diagonally, and start with one green pixel.
- Land must be above the water level (3 out of 50, or 3932 in `heightmap.png`) and sea must be below it.
- Map coordinates count from the bottom left, but image rows count from the top.

[Map file formats](../map-format.md) has the details.

## Known gaps

- No trees or other scenery.
- Vanilla's road shapes, foam, water flow and snow pictures are still in place.
- The camera can zoom out much further than this small map needs.

## Test

- `tct_titles_barony_is_on_the_map` in `mod/tests/tct_tests.txt`: a barony is linked to its province
- `tct_map_terrain_is_set`: a province has the terrain we gave it
