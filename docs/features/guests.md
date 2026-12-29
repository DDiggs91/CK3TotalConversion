# Courts and guests

People who have no land move between courts. They live in a pool of characters attached to each area, visit a ruler as guests, and leave again. These files say who is created, who visits and where people go.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/scripted_character_templates/tct_templates.txt` | Two kinds of new character: a wanderer and a warrior |
| `common/defines/tct_people.txt` | Tells the game to fill the world with those two |
| `common/courtier_guest_management/tct_guests.txt` | When people leave a court, and who may visit |
| `common/guest_system/tct_guest_system.txt` | Where people go when they leave |
| `common/scripted_effects/tct_guest_effects.txt` | A place for those with nowhere better to go, and the move itself |
| `common/on_action/tct_on_actions.txt` | Moves them when the game says they are ready |
| `common/pool_character_selectors/tct_selectors.txt` | How the game finds someone to take over a barony or a temple |

## How it fits together

- **The game only announces that someone is leaving.** Our `on_courtier_ready_to_move_to_pool` and `on_guest_ready_to_move_to_pool` do the moving. Without them, nobody would ever leave.
- Just before that, the game asks `common/guest_system` for a place. In our rules, courtiers go home to the ruler who leads their culture, and guests travel on to a realm next to their host's. If there is no such place, `tct_any_court_as_destination_effect` picks the capital of an independent ruler. The world runs with these rules, but no test checks where people end up.
- Both keys in `tct_guest_system.txt` are required, and the game uses no others.
- The keys in the `tct_guests.txt` and `tct_selectors.txt` files are vanilla's, because the game's code looks them up.

## Make your own

1. Add a template to `tct_templates.txt`.
2. Add its name and a weight to `tct_people.txt`. The two lists must stay in the same order.

## Test

This is in `mod/tests/tct_tests.txt`.

- `tct_characters_warrior_template_works`: a warrior is created with the right skill and an education
