# Travel

Rulers move across the map to reach places, and things can happen on the way. The example adds a journey to another king's capital, two travel options, an unsafe road, a place worth seeing and a travel leader.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/decisions/tct_travel_decisions.txt` | The decision that starts the journey |
| `common/travel/travel_options/tct_travel_options.txt` | Two choices in the travel window: guards or fast horses |
| `common/travel/point_of_interest_types/tct_points_of_interest.txt` | Marks the capitals of kings, and rewards the first visit |
| `common/court_positions/types/tct_travel_leader.txt` | The Caravan Master, who leads the journey |
| `common/scripted_costs/tct_travel_costs.txt` | What the leader costs for each journey |
| `common/modifiers/tct_travel_modifiers.txt` | The unsafe road, and what skills do for a leader |
| `common/on_action/tct_travel_on_actions.txt` | Marks the unsafe road, and decides when there is trouble |
| `common/scripted_effects/tct_travel_effects.txt` | Gives travel experience |
| `common/script_values/tct_travel_values.txt` | A number the game needs for court positions |
| `events/tct_travel_events.txt` | Trouble on the road, and arriving |
| `gfx/interface/icons/travel_options/`, `gfx/interface/icons/point_of_interest_types/` | Icons, plain colors for now |
| `localization/english/tct_travel_l_english.yml` | Text |

## How it fits together

- `start_travel_plan` in the decision does the moving. `on_arrival_event` names the event to fire. The journey home also counts as an arrival, so `on_arrival_destinations = all_but_last` leaves it out.
- If the player closes the travel window without leaving, `on_travel_planner_cancel_on_action` removes the decision's cooldown. Without it, the player would have to wait five years to try again.
- The game works out the danger of each province, but **nothing happens until script fires an event**. `on_travel_plan_movement` does this each time a ruler enters a province. The chance is the danger there minus the traveler's safety, and never less than 1%.
- Icons and texts are found by ID. A travel option needs an icon and a `_desc` text. A point of interest needs an icon and a text named `TRAVEL_POINT_OF_INTEREST_TT_<ID>`.
- The first visit to a marked capital gives the `tct_traveler` [trait](traits.md), or more experience in it.
- Guests of the [fair](activities.md) use the same system. The game moves them itself, so they need none of these files.

## Danger types

**You can't add a danger type.** The kinds of danger, such as bandits, sieges and plague, are a fixed list in the game's code. `DANGER_TYPE_SCORES` in vanilla's `common/defines/00_defines.txt` shows them. Each terrain type also counts as one, so the only new danger type you can make is a new terrain.

You can still make a place dangerous. `tct_unsafe_road_modifier` adds 40 danger to the county of Ridge. We don't know yet which danger type the travel window shows for it.

## Make your own

1. For a new option, copy one in `tct_travel_options.txt`. Add an icon and two texts with its ID.
2. For a new point of interest, copy ours and change which provinces go in the list.
3. For a new road event, add it to `random_events` in `tct_road_danger`.
4. For a new journey, copy the decision and change how it picks `scope:destination`.

## Vanilla names we kept

The game's code or windows look these up by name:

- `travel_leader_court_position`: the travel window opens this position. Its icon and texts are vanilla's.
- `travel_leader`: the cost of a leader.
- `stewardship_modifier` and `martial_modifier`: what each point of a skill gives. In vanilla these also change other things, such as taxes. Ours only give travel speed and safety.
- `court_position_liege_score_base_value`: part of how the AI hires people.

## Test

These are in `mod/tests/tct_travel_tests.txt`.

- `tct_travel_unsafe_road_is_marked`: the unsafe road is there from the start
- `tct_travel_leader_can_be_appointed`: a king can give a courtier the job
- `tct_travel_king_can_visit_a_capital`: a king can take the decision
- `tct_travel_journey_starts_with_an_option`: a journey starts, and an option can be added to it

A test cannot wait for a journey to end. Arriving, trouble on the road, visiting a marked capital and the travel window all need a check in the game.
