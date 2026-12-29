# Hooks

A hook is power over someone who owes you, or fears you. In the example, a good visit can earn you a favour, and an interaction turns it into gold.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/hook_types/tct_hook_types.txt` | A weak hook, a strong hook, and one that the game's code looks up |
| `events/tct_visit_events.txt` | `tct_visit.1` can give the weak hook |
| `common/character_interactions/tct_hook_interactions.txt` | Spends it for 50 gold |

## How it fits together

- `add_hook` gives a hook and `use_hook` spends it. A weak hook is then gone. A strong one can be used again after a pause.
- `has_hook_of_type` looks for one kind of hook. `has_usable_hook` accepts any kind that is ready to use.
- Nothing gives the strong hook, `tct_life_debt_hook`, yet. It is there to show the difference.

## Make your own

1. Add a hook type and a text with the same ID.
2. Give it with `add_hook` in an event or an interaction. Check `can_add_hook` first.
3. Spend it with `use_hook`.

## Vanilla parts we kept

`house_head_hook` keeps its vanilla ID, because the game's code looks it up.

## Test

- `tct_hooks_favour_can_be_called_in` in `mod/tests/tct_tests.txt`: calling in a favour uses it up
