# Landed titles

The hierarchy of empires, kingdoms, duchies, counties and baronies. The example has one empire, three kingdoms, six duchies, twelve counties and 36 baronies.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/landed_titles/tct_landed_titles.txt` | The whole hierarchy |
| `localization/english/tct_titles_l_english.yml` | Names, and adjectives ending in `_adj` |

## How it fits together

- The first letter sets the tier: `e_`, `k_`, `d_`, `c_` or `b_`.
- `province` in a barony must be a province number from `map_data/definition.csv`. Every land province needs exactly one barony.
- `capital` names a county, even for a kingdom.
- `descriptor.mod` drops the vanilla folder with `replace_path`. Otherwise vanilla's titles would point at provinces our map does not have.

## Make your own

1. Add the title inside its parent, with a color.
2. For a new barony, add its province to the map first. See [Map](map.md).
3. Add its name and adjective to the localization file.
4. Give it a holder. See [Title and province history](history.md).

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_titles_kingdom_has_holder`: a kingdom exists and has the right ruler
- `tct_titles_barony_is_on_the_map`: a barony is linked to its province
