# Court positions

Paid jobs for people at court. The example has two: a storyteller for rulers with a royal court, who can also be given a task, and a gardener for any count or higher.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/court_positions/types/tct_court_positions.txt` | The two positions |
| `common/court_positions/tasks/tct_court_position_tasks.txt` | The storyteller's task |
| `common/script_values/tct_court_position_values.txt` | Who the AI wants to hire |
| `common/script_values/tct_court_values.txt` | `court_position_liege_score_base_value`, which the game's code looks up |
| `common/scripted_triggers/tct_court_triggers.txt` | Who can hold a position |
| `gfx/interface/icons/court_position_types/`, `gfx/interface/icons/court_position_task_types/` | Icons, plain colors for now |
| `localization/english/tct_court_l_english.yml` | Text |

## How it fits together

- **Aptitude** says how good someone is at the job, from 0 to 100. `aptitude_level_breakpoints` cuts it into five levels, and `scaling_employer_modifiers` gives the ruler a bonus for each.
- **Salary** is paid every month by the ruler, and goes to the person with the job.
- **A task is optional.** It costs extra and gives an extra bonus. The storyteller's makes the [royal court](royal-court.md) grander.
- `valid_position` says who can hire, and `valid_character` says who can be hired. The game keeps checking the second one, so it must also allow the person who already has the job.
- **The AI can get stuck hiring and firing the same person.** To avoid that, its score must not depend on whether they have the job now.
- Positions do not need a royal court. Only our storyteller asks for one.

## Make your own

1. Copy a position. Change its skill, salary, bonuses and rules.
2. If it needs a task, add one that names it in `court_position_types`.
3. Add an icon with the same name as the position, 70 by 70 pixels. A task's icon is 140 by 140.
4. Add a name and a `_desc` text for each.

## Test

These are in `mod/tests/tct_court_tests.txt`.

- `tct_court_positions_king_can_hire_storyteller`: a king can hire someone as storyteller
- `tct_court_positions_count_can_hire_gardener`: a count can hire a gardener but not a storyteller
