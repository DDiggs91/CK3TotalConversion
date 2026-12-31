# Men-at-arms

Professional soldiers. The examples are spearmen who are strong on high ground, and riders whom the spearmen counter.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/men_at_arms_types/tct_men_at_arms.txt` | The regiments |
| `common/men_at_arms_types/tct_nomad_riders.txt` | Soldiers that only [nomads](nomads.md) get |
| `localization/english/tct_realm_l_english.yml` | Text for the spearmen |
| `localization/english/tct_basics_l_english.yml` | Text for the riders |

## How it fits together

- `type` is the base type. It decides which bonuses apply and which regiments counter it.
- The spearmen's `can_recruit` asks for `tct_innovation_drill`, which only the Eastern culture has at the start. Anyone can recruit the riders.

## Make your own

1. Copy the regiment and change its numbers, terrain bonuses and counters.
2. Choose who can recruit it with `can_recruit`.
3. Add its two text entries: the ID and `_flavor`.

## Vanilla parts we kept

- The names of the base types `pikemen` and `light_cavalry`, and their pictures.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_men_at_arms_spearmen_can_be_created`: a ruler with the innovation can get the regiment
