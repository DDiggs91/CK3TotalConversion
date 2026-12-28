# Characters

The people who exist when the game starts. The example has nine rulers, plus a spouse and a child for each king or queen.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `history/characters/tct_characters.txt` | Everyone, grouped by kingdom |
| `localization/english/tct_names_l_english.yml` | Their names |

## How it fits together

- Titles, dynasties and family members refer to a character by ID, such as `tct0001`.
- `name` is a localization key, not the name itself.
- Each character needs a `birth` date. Without a `death` date, they are alive.
- Culture, faith, dynasty and traits must all exist.

## Make your own

1. Copy a character, and give it a new ID and birth date.
2. Link family with `father` and `mother`. Use `add_spouse` in a date block for a marriage.
3. Give them a title in `history/titles/` if they should rule.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_characters_family_is_linked`: a child has the right parents
