# Character interactions

The entries in the menu you get by right-clicking a character. Wars and the friendly visit scheme use interactions too, and have their own pages.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/common/character_interactions/` | What it does |
|---|---|
| `tct_realm_interactions.txt` | Marriage and granting titles |
| `tct_prison_interactions.txt` | Imprisoning, releasing and ransoming |
| `tct_vassal_interactions.txt` | Taking a title back from a vassal |
| `tct_diplomacy_interactions.txt` | Calling an ally to war and breaking a betrothal |

Other parts:

| File in `mod/` | What it does |
|---|---|
| `common/scripted_triggers/tct_triggers.txt` | Who is free to marry, and which two people could marry |
| `common/script_values/tct_interaction_values.txt` | The ransom, and the strength check used when taking a title back |
| `localization/english/tct_basics_l_english.yml`, `tct_politics_l_english.yml` | Descriptions |

## How it fits together

- The character who acts is `scope:actor`, and the one they act on is `scope:recipient`.
- In a marriage, `scope:secondary_actor` and `scope:secondary_recipient` are the two who marry. In a ransom, the prisoner is `scope:secondary_recipient`, because the recipient is whoever pays.
- `special_interaction` turns on rules built into the game. The game moves the title when one is granted or taken back, and it marries the couple. **Don't do these again in `on_accept`.** Our script only adds a reward or a price there.
- How many spouses someone may have needs two things: a doctrine with `number_of_spouses`, and the `can_have_multiple_spouses` flags on a law.
- `tct_imprison_interaction` is the simplest one. It needs no built-in rules or special window.
- The computer does not imprison anyone or take titles back in the example. Raise `ai_will_do` and `ai_frequency` to change that.

## Make your own

1. Start from `tct_imprison_interaction`.
2. Set `is_shown` for when it appears, and `is_valid_showing_failures_only` for when it can be used.
3. Put what happens in `on_accept`. If the other character may refuse, replace `auto_accept` with `ai_accept`, and put the result of a refusal in `on_decline`.
4. Add two texts: the ID and `_desc`.

## Vanilla parts we kept

- `common/character_interactions/tct_code_needs.txt` holds 13 empty interactions that the game's code looks up by name.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_marriage_faith_limits_spouses`: a second marriage depends on the faith
- `tct_marriage_close_family_is_refused`: parents and children cannot marry
- `tct_interactions_king_can_imprison_a_vassal`: the interaction puts a vassal in prison
- `tct_interactions_prisoner_can_be_released`: a prisoner goes free

The others open special windows, so they need a check in the game.
