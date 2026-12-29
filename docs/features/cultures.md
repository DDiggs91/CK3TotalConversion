# Cultures

The example has three cultures. Two share a heritage and language, and one is unrelated.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/culture/cultures/tct_cultures.txt` | The cultures |
| `common/culture/pillars/tct_pillars.txt` | Ethos, heritage, language, martial custom, and how the culture's head is chosen |
| `common/culture/traditions/tct_traditions.txt` | Optional extras |
| `common/culture/eras/tct_eras.txt` | Two eras |
| `common/culture/innovations/tct_innovations.txt` | Three innovations |
| `common/culture/name_lists/tct_name_lists.txt` | Names for generated characters and dynasties |
| `history/cultures/tct_*.txt` | Starting era and innovations |
| `localization/english/tct_culture_l_english.yml` | Names and descriptions |

## How it fits together

- A culture needs one pillar of each of the five types and a name list.
- Each name in a name list is a localization key.
- Provinces and characters use a culture by its ID.
- `tct_innovation_drill` unlocks our [men-at-arms](men-at-arms.md).

## Make your own

1. Copy a culture and change its color and name.
2. Reuse our pillars, or add your own.
3. To give it innovations at the start, add a file in `history/cultures/`, named exactly like the culture. A file named after its heritage also works, for every culture that has none of its own. Do not use `join_era` for the first era, because the culture has it already.
4. Set it on some provinces and characters. See [Title and province history](history.md) and [Characters](characters.md).
5. Add its three texts: the ID, `_collective_noun` and `_prefix`.

## Vanilla parts we kept

- The parameter `martial_custom_equal_combatant`, because vanilla's rules look for that name.
- The names ending in `_gfx` and the ethnicities, because they point to vanilla's art.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_cultures_north_has_our_traits`: a culture has the right heritage, tradition and innovation
