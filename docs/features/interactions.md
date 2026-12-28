# Character interactions

The entries in the menu you get by right-clicking a character. The examples are arranging a marriage and granting a title. Wars and the friendly visit scheme use interactions too, and have their own pages.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/character_interactions/tct_realm_interactions.txt` | Marriage and granting titles |
| `common/scripted_triggers/tct_triggers.txt` | `tct_can_marry`, the check for who is free to marry |
| `localization/english/tct_basics_l_english.yml` | Descriptions |

## How it fits together

- The character who acts is `scope:actor`, and the one they act on is `scope:recipient`.
- In a marriage, `scope:secondary_actor` and `scope:secondary_recipient` are the two who marry.
- `special_interaction` turns on rules built into the game. When granting a title, the game moves the title itself, so our script only adds a reward.

## Make your own

1. Start from `tct_friendly_visit_interaction` in `tct_interactions.txt`, which needs no special window.
2. Set `is_shown` for when it appears, and `is_valid_showing_failures_only` for when it can be used.
3. Put what happens in `on_accept`. Add `ai_accept` if the other character may refuse.

## Vanilla parts we kept

- `common/character_interactions/tct_code_needs.txt` holds 13 empty interactions that the game's code looks up by name.

## Test

None yet. The scripted tests cannot open these windows, so this needs a check in the game.
