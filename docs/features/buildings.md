# Buildings

Buildings stand in districts, and districts stand in holdings. The example is a craft district with a workshop that has two levels.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/buildings/tct_buildings.txt` | The workshop, and the main building of the district |
| `common/districts/tct_districts.txt` | The district |
| `common/holdings/00_holdings.txt` | Replaces the vanilla file, and lists our districts |
| `common/districts/tct_holding_districts.txt` | The main district of each kind of holding |
| `common/buildings/tct_holding_buildings.txt` | The main buildings, which give most of the gold and soldiers |
| `history/provinces/tct_provinces.txt` | Builds one in Frost 1 at the start |
| `localization/english/tct_realm_l_english.yml` | Names and descriptions |

## How it fits together

- The holding must list the district in `districts`, or nobody can build it.
- The district must list the first level of each building in `buildings`.
- `next_building` links a level to the one above it.
- Older guides leave out districts, and put buildings straight into holdings.

## Make your own

1. Add the building, with one entry for each level.
2. List it in a district, either ours or a new one.
3. List a new district in `00_holdings.txt`.
4. Add the text: `<id>`, `<id>_desc`, `building_type_<id>` and `building_type_<id>_desc`.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_buildings_district_and_workshop_exist`: the district and workshop set in history were built
