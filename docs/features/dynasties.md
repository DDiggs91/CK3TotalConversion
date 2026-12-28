# Dynasties

Families that characters belong to. The example has nine, one for each ruler.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/dynasties/tct_dynasties.txt` | The dynasties |
| `localization/english/tct_names_l_english.yml` | Their names |

## How it fits together

- Characters join with `dynasty` in `history/characters/`.
- `culture` must be one of ours.
- The game invents a coat of arms when none is defined. Custom ones are out of scope.

## Make your own

1. Add a dynasty with a name and culture.
2. Add the name to the localization file.
3. Set `dynasty` on at least one character.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_dynasties_child_shares_dynasty`: a child belongs to their parent's dynasty
