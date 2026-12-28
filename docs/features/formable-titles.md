# Formable titles

A title that nobody holds at the start, and a decision that creates it. The example is an empire for a ruler who controls two of the three kingdoms.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/landed_titles/tct_landed_titles.txt` | `e_tct_example` |
| `common/decisions/tct_decisions.txt` | `tct_form_empire_decision` |
| `localization/english/tct_gameplay_l_english.yml` | Text |

## How it fits together

- The title has no holder in `history/titles/`, so it does not exist at the start.
- The effect creates the title in three steps: open a title change, set the new holder, then resolve the change.
- A ruler could also create the empire in the usual way, by holding enough of its land.

## Make your own

1. Add the title to the hierarchy with no holder in history.
2. Copy the decision, and change the title and the conditions.
3. To block the usual way, add a `can_create` that is never true to the title.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_formable_empire_can_be_created`: the decision is refused without two kingdoms, and the creation steps work
