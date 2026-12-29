# Title types

What titles of the same kind have in common: whether they own land, how they are inherited, and what their holder is called. The example is a guild, which a ruler can found and pass on.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/title_types/tct_title_types.txt` | The guild, and the seven types that the game's code needs |
| `common/scripted_effects/tct_guild_effects.txt` | Creates the title |
| `common/decisions/tct_decisions.txt` | `tct_found_guild_decision` lets a ruler found it |

## How it fits together

- A title gets its type from the `prefix` in its ID, such as `d_mc_example`, or from `type` in `create_dynamic_title`.
- `always_follows_primary_heir` keeps the guild with the main heir, whatever the succession law says.
- The global variable `tct_guild` remembers that the guild exists, so that there is only one.

## Make your own

1. Copy `tct_title_type_guild` and give it a new ID and prefix.
2. Create a title of that type with `create_dynamic_title`. Give it a name.

## Vanilla parts we kept

Vanilla marks seven types as used by the game's code. We keep them as short versions, under their own IDs.

## Test

- `tct_titles_guild_can_be_founded` in `mod/tests/tct_tests.txt`: the king gets the new title
