# Map file formats

What we have worked out about CK3's map files, from the game files for 1.21.2. Our own map loads in the game. What that proved, and what is still open, is at the end.

## Files in `map_data/`

| File | What it holds |
|---|---|
| `default.map` | Names the other files, and lists which provinces are sea, lakes, rivers or impassable |
| `definition.csv` | One line per province: `id;red;green;blue;name;x;`. The first line is `0;0;0;0;x;x;`. |
| `provinces.png` | 8-bit RGB. Each province is an area painted in its colour from `definition.csv`. |
| `rivers.png` | 8-bit image with a colour palette, the same size as `provinces.png` |
| `heightmap.png` | 16-bit greyscale source for the terrain height. Vanilla's is twice the width and height of `provinces.png`. |
| `packed_heightmap.png`, `indirection_heightmap.png`, `heightmap.heightmap` | The height data in packed form. `heightmap.heightmap` names the two images. |
| `adjacencies.csv` | Extra connections, such as sea crossings. It ends with a line of `-1` values. |
| `climate.txt`, `seasons.txt`, `island_region.txt`, `geographical_regions/` | Winters, seasons and named regions |
| `positions.txt`, `nodes.dat` | Present in vanilla, but not in After the End, so probably not required |

## What depends on the map's size

Changing the size means changing all of these together:

- `provinces.png`, `rivers.png` and the height files.
- `WORLD_EXTENTS_X` and `WORLD_EXTENTS_Z` in `common/defines`: the width and height of `provinces.png`, minus one. Vanilla's map is 9216 x 4608, so they are 9215 and 4607.
- `gfx/map/terrain/detail_index.tga` and `detail_intensity.tga`, which say which ground textures appear where, and `colormap.dds`.
- Everything placed on the map in `gfx/map/map_object_data/`: trees, bridges, and the positions of buildings, armies, battles and sieges. These use map coordinates, so vanilla's would land in the wrong places or off the map.
- The clouds around the map: `gfx/map/surround_map/surround_mask.dds`, a picture stretched over the whole map. Vanilla's has the shape of vanilla's world, and hides the edges of any other. White shows clouds, and black shows the map. Its red channel is the clouds' shadow, green the clouds, and blue the edge of the zoomed-out map.

## How heights are packed

`tools/map/pack_heightmap.py` does this for you. Running it with `--verify` on vanilla's files confirms the description below.

- The height map is split into blocks of 64 x 64 pixels. `indirection_heightmap.png` has one pixel for each block.
- Each block is stored as a square tile at one of five levels of detail. Flat areas use smaller tiles.

  | Level | Tile size | Takes every |
  |---|---|---|
  | 0 | 65 x 65 | pixel |
  | 1 | 33 x 33 | 2nd pixel |
  | 2 | 17 x 17 | 4th pixel |
  | 3 | 9 x 9 | 8th pixel |
  | 4 | 5 x 5 | 16th pixel |

- In the indirection image, red and green are the tile's column and row within its level, blue is `2^(4 - level)`, and alpha is the level.
- `level_offsets` in `heightmap.heightmap` gives the row in `packed_heightmap.png` where each level starts. **Rows count from the bottom of the image.**
- A tile is one pixel wider than its block, so that it shares an edge with the next tile. It covers image rows from one above the block to the block's last row, and columns from the block's first to one past its last.
- **Where a tile touches a less detailed one, its edge is changed to follow that neighbour's edge exactly.** Without this there would be cracks in the terrain.
- Identical tiles, such as open sea, are stored once and shared.

## Other pictures drawn in the shape of the map

These still show vanilla's continents until they are replaced: `flat_maps/flatmap.dds` and `colormap.dds` in `gfx/map/terrain/`, `watercolor_rgb_waterspec_a.dds`, `foam_map.dds` and `flowmap.dds` in `gfx/map/water/`, and `gfx/map/textures/snow_mask.dds`. Our map replaces the first three.

`gfx/map/spline_network/spline_network.splnet` holds the shapes of vanilla's roads and trade routes. `common/roads/road_types/_road_types.info` explains how to save a new one from the game's map editor.

## Ground textures

`detail_index.tga` and `detail_intensity.tga` are the size of `provinces.png`. Each pixel can mix up to four textures, one in each colour channel. The index is the texture's position in `materials.settings`, counting from 0, and 255 means unused. The intensities of a pixel add up to 255. Rows are stored from the bottom up.

## Seen in the game (1.21.2)

- Our map loads with our own packed height files.
- `nodes.dat` is not needed.
- The road shapes in `gfx/map/spline_network/` can be an empty network. Vanilla's own would draw its roads on our map.
- `player_stack_locators.txt` and `combat_locators.txt` need an entry for province 0, which vanilla's files also have.

## Still open

- Whether `positions.txt` can be left out, and the smallest map size the game accepts.
