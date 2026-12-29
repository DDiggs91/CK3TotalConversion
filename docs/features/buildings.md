# Buildings

Buildings stand in districts, and districts stand in holdings. The example is a craft district with a workshop that has two levels.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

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
- The district's main building says how many buildings fit: `building_slots_for_host_district` in `tct_craft_hall_1` is 2, one for each building we list. A district may list more than fit, and the player then has to choose.
- `next_building` links a level to the one above it.
- Older guides leave out districts, and put buildings straight into holdings.

## Make your own

1. Add the building, with one entry for each level.
2. List its first level in a district, either ours or a new one. The checker tells you if you forget.
3. If all its buildings should fit at once, raise `building_slots_for_host_district` in the district's main building.
4. List a new district in `00_holdings.txt`.
5. Add the text: `<id>` and `<id>_desc` for each level, and `building_type_<id>` and `building_type_<id>_desc` for the first level only. The checker does not ask for the `_desc` texts.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_buildings_district_and_workshop_exist`: the district and workshop set in history were built
