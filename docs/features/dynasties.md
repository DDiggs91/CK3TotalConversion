# Dynasties

Families that characters belong to. The example has nine, one for each ruler, and one legacy: a row of perks that a dynasty buys with renown.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/dynasties/tct_dynasties.txt` | The dynasties |
| `common/dynasty_legacies/tct_legacies.txt` | The legacy |
| `common/dynasty_perks/tct_perks.txt` | Its five perks |
| `gfx/interface/icons/dynasty/tct_roads_legacy_track.dds` | The legacy's icon |
| `gfx/interface/illustrations/legacy_tracks/tct_roads_legacy_track.dds` | The legacy's background, a plain color for now |
| `localization/english/tct_names_l_english.yml` | The dynasties' names |
| `localization/english/tct_legacies_l_english.yml` | The legacy's text |

## How it fits together

- Characters join with `dynasty` in `history/characters/`.
- `culture` must be one of ours.
- **Keep at least one legacy.** Without any, the game crashes when a dynasty's window opens.
- Perks are bought in the order they are written. `character_modifier` helps every member for good, and `effect` happens once.
- The game finds both pictures by the legacy's ID.
- The game invents a coat of arms when none is defined. Custom ones are out of scope.

## Make your own

1. Add a dynasty with a name and culture.
2. Add the name to the localization file.
3. Set `dynasty` on at least one character.

For a legacy, copy the one in `tct_legacies.txt` and its perks. Give each a new ID and the text `<ID>_name`, and give the legacy `<ID>_desc` and its two pictures.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_dynasties_legacy_can_be_bought`: a dynasty can get the legacy's first perk
- `tct_dynasties_child_shares_dynasty`: a child belongs to their parent's dynasty
