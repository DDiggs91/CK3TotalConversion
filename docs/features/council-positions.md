# Council positions

An extra seat on the council, with one task that makes construction cheaper.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/council_positions/tct_council_positions.txt` | The seat |
| `common/council_tasks/tct_council_tasks.txt` | Its task |
| `localization/english/tct_realm_l_english.yml` | Names and descriptions |

## How it fits together

- `valid_position` limits the seat to rulers whose [government](government.md) has our flag.
- Every seat needs a task with `default_task = yes`.
- **The seat will probably not show in the council window.** Vanilla's `gui/window_council.gui` names each seat it shows. We will make the smallest change needed once we can see it in the game.

## Make your own

1. Add the seat, and say who can have it and who can fill it.
2. Add at least a default task that names the seat in `position`.
3. Add the text entries.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_council_builder_can_be_appointed`: a character can be put in the seat
