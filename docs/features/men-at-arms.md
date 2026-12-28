# Men-at-arms

Professional soldiers. The example is a spear regiment that is strong on high ground.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/men_at_arms_types/tct_men_at_arms.txt` | The regiment |
| `localization/english/tct_realm_l_english.yml` | Name and description |

## How it fits together

- `type` is the base type. It decides which bonuses apply and which regiments counter it.
- `can_recruit` asks for `tct_innovation_drill`, which only the Eastern culture has at the start.

## Make your own

1. Copy the regiment and change its numbers, terrain bonuses and counters.
2. Choose who can recruit it with `can_recruit`.
3. Add its text entries.

## Vanilla parts we kept

- The base type `pikemen`, and its picture.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_men_at_arms_spearmen_can_be_created`: a ruler with the innovation can get the regiment
