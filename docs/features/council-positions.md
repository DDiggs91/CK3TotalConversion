# Council positions

The six council seats every ruler has, plus one extra seat of our own. Each seat has a task, and the steward has a second one that improves a county.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/council_positions/tct_main_council.txt` | The six usual seats |
| `common/council_positions/tct_council_positions.txt` | The extra seat |
| `common/council_tasks/tct_main_council_tasks.txt` | Tasks for the usual seats |
| `common/council_tasks/tct_council_tasks.txt` | The task for the extra seat |
| `common/pool_character_selectors/tct_selectors.txt` | `pool_court_chaplain`, which finds a chaplain |
| `localization/english/tct_politics_l_english.yml` | Names and descriptions. The extra seat's are in `tct_realm_l_english.yml`. |

## How it fits together

- **Keep the IDs of the six seats.** Vanilla's `gui/window_council.gui` looks each one up by name. Their names, such as "Chancellor", also come from vanilla's text.
- **The extra seat will probably not show in the council window,** for the same reason. We will make the smallest change needed once we can see it in the game.
- `valid_position` says who has the seat, and `valid_character` says who can fill it. The extra seat is only for rulers whose [government](government.md) has our flag.
- Every seat needs one task with `default_task = yes`.
- Most tasks run forever and give the ruler a modifier that grows with the councillor's skill. `tct_task_improve_county` is the other kind: it targets a county, fills a bar and then ends.

## Make your own

1. Add the seat, and say who can have it and who can fill it.
2. Add at least a default task that names the seat in `position`.
3. Add the texts: `<seat>`, `<seat>_possessive` and `<seat>_desc`, then `<task>`, `<task>_desc` and `<task>_modifier`. The checker does not notice if `<task>` and `<task>_desc` are missing.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_council_builder_can_be_appointed`: a character can be put in the extra seat
- `tct_council_chancellor_can_be_appointed`: a vassal can be made chancellor
