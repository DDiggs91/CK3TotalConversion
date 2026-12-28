# Lifestyles

A long-term path for a character. The example has one lifestyle with one focus and three perks.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/lifestyles/tct_lifestyles.txt` | The lifestyle |
| `common/focuses/tct_focuses.txt` | The focus |
| `common/lifestyle_perks/tct_perks.txt` | The perk tree |
| `common/modifier_definition_formats/tct_formats.txt` | How to write the lifestyle's experience bonuses |
| `gfx/interface/icons/lifestyle_tree_backgrounds/tct_craft.dds` | The background of the tree, a plain color for now |
| `localization/english/tct_gameplay_l_english.yml` | Text |

## How it fits together

- Choosing the focus earns experience, and each level buys a perk.
- `parent` links a perk to the one before it, and `position` places it in the tree.
- The background picture must have the same name as the tree.
- Vanilla's lifestyle window has a background for each of its own lifestyles. We don't know yet how it shows a new one.

## Make your own

1. Add a lifestyle and at least one focus.
2. Add its two experience bonuses to `common/modifier_definition_formats/tct_formats.txt`, with a text for each.
3. Add perks with a new `tree` name, starting with one that has no `parent`.
4. Add a background picture named after the tree.
5. Add the text, including `<tree>_name`.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_lifestyles_focus_and_perk`: a character can choose the focus and get the first perk
