# Epidemics

Diseases that start in one barony and spread across the map, making people ill and hurting the counties they reach. The example is a mild fever, with a physician who treats it and an infirmary that keeps it down.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

This is an iteration 2 feature in the [plan](../../PLAN.md).

## Files

| File in `mod/` | What it does |
|---|---|
| `common/epidemics/tct_epidemics.txt` | The fever: how it starts, spreads, infects people and hurts counties |
| `common/script_values/tct_epidemic_values.txt` | Keeps it away for 10 years from a barony that just had it |
| `common/traits/tct_epidemic_traits.txt` | The trait a sick person has |
| `common/scripted_effects/tct_epidemic_effects.txt` | Falling ill and recovering |
| `common/deathreasons/tct_epidemic_deaths.txt` | The cause of death |
| `events/tct_epidemic_events.txt` | The event when it reaches a ruler's capital, and a hidden one for recovery |
| `common/modifiers/tct_epidemic_modifiers.txt` | The result of each choice in the event |
| `common/court_positions/types/tct_epidemic_positions.txt` | The physician |
| `common/buildings/tct_epidemic_buildings.txt` | The infirmary, which can be built in the [craft district](buildings.md) |
| `common/defines/tct_epidemic.txt` | Turns off vanilla's outbreak events, which are gone |
| `gfx/interface/icons/epidemics/tct_fever.dds` | Icon, a plain color for now |
| `localization/english/tct_epidemic_l_english.yml` | Text |

## How it fits together

- **The epidemic and its trait need each other.** `trait` in the epidemic names the trait, but the game does not give it to anyone. `on_character_infected` has to do that.
- **Nothing ends an illness by itself.** `tct_catch_fever_effect` plans the hidden event `tct_epidemic.2`, which removes the trait after 4 to 6 months. With a physician at court it takes 2 to 3 months. Someone who has recovered is safe for 10 years.
- **Death needs no script.** The trait lowers health, and the game rolls for death each month when health is below 3. `epidemic = tct_fever` in the death reason tells the game to use that reason, and to add the death to the epidemic's toll.
- `infection_levels` is how bad things are in one barony, from 0 to 100. `outbreak_intensities` is how far one outbreak goes: minor, major or apocalyptic.
- `epidemic_resistance` lowers the infection level. It comes from the infirmary, the physician and both choices in the event.
- The icon must have the same name as the epidemic. The epidemic's name comes from the text `epidemic_<id>`.
- Legends came in the same DLC, but epidemics work without them.

## How often it happens

The game rolls `outbreak_chance` once a year for **every barony**, so the total depends on the size of the map. With our 36 baronies and 0.18% each, expect about 3 outbreaks in 50 years. Each reaches about 5 baronies. We estimate that the fever kills about 2% of people over that time, and under 10% with very bad luck. This comes from a rough simulation outside the game, which had to guess some of the rules. Check it in a long run.

On a map ten times larger, divide the outbreak chances by ten.

An apocalyptic outbreak never starts by itself. To start one, use the console: `spawn_epidemic tct_fever 1 apocalyptic`. The number is the province.

## Make your own

1. Copy the epidemic, and change its trait, color and chances.
2. Add the trait and a death reason that names the epidemic.
3. Copy the two effects and the recovery event, and change the trait in them. Give the new disease its own immunity flag.
4. Add an icon and the texts `epidemic_<id>`, `trait_<id>`, `trait_<id>_desc` and one for the death reason.

## Vanilla parts we kept

- **The ID `court_physician_court_position`.** Vanilla's `gui/window_epidemics.gui` looks it up by name to offer the job. The physician also uses vanilla's name, description and icon.
- **`court_position_liege_score_base_value`,** in `common/script_values/tct_code_needs.txt`. Vanilla's notes say the game works out this value when the AI hires.
- Vanilla's `common/deathreasons` is kept, and some of its entries name vanilla epidemics that are gone, such as `smallpox`. The game may report them in its log.

## Test

These are in `mod/tests/tct_epidemic_tests.txt`. None of them can wait for time to pass, so they do not prove that the fever spreads or that people recover on time.

- `tct_epidemic_outbreak_infects_a_barony`: an outbreak can start in a barony
- `tct_epidemic_person_falls_ill`: a person gets the trait
- `tct_epidemic_person_recovers_and_is_immune`: recovery removes the trait and protects the person
- `tct_epidemic_fever_can_be_a_cause_of_death`: someone can die of the fever
- `tct_epidemic_physician_can_be_appointed`: the king can hire a physician
- `tct_epidemic_closed_gates_give_resistance`: closing the gates protects the county
