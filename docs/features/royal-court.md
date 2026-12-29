# Royal court

A throne room for kings and emperors. A grand court gives bonuses, costs money, and brings people with requests. The example has one court type, one paid amenity with three levels, and one petition.

**Status: loads, and its tests passed in the game (1.21.2). The throne room has not been looked at yet.**

It needs the Royal Court DLC.

## Files

| File in `mod/` | What it does |
|---|---|
| `common/governments/tct_governments.txt` | Turns courts on, with `royal_court = any` |
| `common/court_types/tct_court_types.txt` | The court type, with bonuses at grandeur levels 1, 4 and 7 |
| `common/court_amenities/tct_court_amenities.txt` | What the court spends money on |
| `common/script_values/tct_court_values.txt` | The grandeur people expect, and the price of the amenity |
| `common/modifiers/tct_court_grandeur.txt` | What happens above or below that level |
| `common/decisions/tct_court_decisions.txt` | The "Hold Court" button in the throne room |
| `common/on_action/tct_court_on_actions.txt` | Brings a petitioner now and then without the button |
| `events/tct_court_events.txt` | The petition |
| `common/opinion_modifiers/tct_court_opinions.txt` | What the petitioner thinks afterwards |
| `common/scripted_triggers/tct_court_triggers.txt` | Who can come with a petition |
| `common/artifacts/slots/tct_court_slots.txt` | Places for artifacts in the throne room, all empty |
| `common/customizable_localization/tct_court_texts.txt` | Words that vanilla's court windows ask for |
| `gfx/court_scene/scene_cultures/00_default_cultures.txt` | Which throne room a ruler gets |
| `gfx/court_scene/character_roles/00_default_roles.txt` | Who stands where in it |
| `localization/english/tct_court_l_english.yml` | Text |

## How it fits together

- **Turning courts off:** set `royal_court = none` in the government. The other files can stay. The button hides itself, and the storyteller can no longer be hired.
- **Why only kings and up:** `MIN_ROYAL_COURT_TIER` in vanilla's defines says so.
- **Grandeur** goes from 0 to 100 and moves slowly towards a target. Our amenity and the [storyteller's task](court-positions.md) raise the target with `court_grandeur_baseline_add`. `COURT_GRANDEUR_LEVELS` in the defines turns the number into a level from 0 to 10.
- **One court type must have `default = yes`,** and its `is_shown` and `is_valid` must allow every ruler with a court. With only one type, there is nothing else to pick.
- **The petition is a `court_event`,** so it plays in the throne room and waits there for an answer. `court_scene` says where the petitioner stands.

## Make your own

- **A court type:** copy ours, without `default`. Add its name, `_desc` and `_tooltip_desc` texts.
- **An amenity level:** add it below the others. Give it a bigger price and a smaller `ai_will_do`. Its icon is the picture with the same name in `gfx/interface/icons/amenities/`.
- **A petition:** add an event with `type = court_event`, and list it in `on_trigger_court_events`.
- **Another throne room:** change the triggers in `00_default_cultures.txt`. The rooms already exist for each name in it.

## Vanilla parts we kept or removed

- **All of `gfx/court_scene/` stays, except two files.** It holds the rooms, cameras, lights and places to stand. The scene cannot work without it, and making new rooms is 3D art. We replaced the two files whose rules asked for cleared content. Every name in them must stay, because the rooms refer to them.
- **The amenity IDs are vanilla's.** The amenities window looks up four categories by name. Three of ours have a single free level that does nothing. The level IDs are vanilla's too, so that vanilla's icons and names fit.
- **There are no artifacts or inspirations.** The court does not seem to need them. The slots are there because the rooms name them.

## Test

These are in `mod/tests/tct_court_tests.txt`.

- `tct_court_king_has_royal_court`: a king has a court of our type
- `tct_court_count_has_no_royal_court`: a count has none
- `tct_court_amenity_can_be_raised`: the amenity's second level can be set
- `tct_court_grandeur_can_be_set`: grandeur can be raised to 50. The level does not follow at once, so the test does not check it.
- `tct_court_king_can_hold_court`: the "Hold Court" decision is available

No test can look at the throne room or play the petition. Check those in the game.
