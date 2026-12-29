# Keeping a world going for 50 years

A world can load without errors and still die out. Rulers have no children, wars never end, or nobody earns any gold. This page says what the game does by itself, and what a total conversion must add.

**Status: tried in the game (1.21.2).** With the computer playing every ruler, the world ran from 1000 to past 1230 AD more than once, without a crash or freeze. Kingdoms, wars and new rulers were still there at the end. To repeat it, start the game with `ck3.py launch --mode play --title k_tct_north`, then run `ck3.py test unattended_start`. It takes about a minute. The "by itself" column was worked out from vanilla's files.

## Settings the AI needs

`common/script_values/tct_ai_values.txt` holds numbers the game's code looks up by name, such as `fill_building_slot_chance`, `upgrade_building_chance` and `ai_title_creation_weight`. Without them the game only logs that they are missing, and the AI has no reason to build or to create titles. With them, the AI created the empire in our test runs.

## What the game does by itself, and what it needs from you

| Part of the world | The game does | You must add |
|---|---|---|
| **Base numbers** | Applies fixed modifiers to every character, county and province | The modifiers themselves, under vanilla's names: [tct_basic_modifiers.txt](../mod/common/modifiers/tct_basic_modifiers.txt) |
| **Gold and soldiers** | Adds up income and levies, and runs the computer's budgets | A main district and building for each kind of holding: [districts](../mod/common/districts/tct_holding_districts.txt) and [buildings](../mod/common/buildings/tct_holding_buildings.txt). Things to spend on: [buildings](features/buildings.md) and [men-at-arms](features/men-at-arms.md) |
| **Prestige and piety** | Keeps count | A steady source. Ours are held titles and learning, in the basic modifiers. Our conquest war costs 100 prestige |
| **Births** | Pregnancy, fertility by age, limits on children | Nothing, as long as people marry |
| **Marriage** | Looks for matches between courts | The [marriage interaction](../mod/common/character_interactions/tct_realm_interactions.txt), and a fallback for when there are no matches: `tct_find_a_spouse` |
| **Ageing and death** | Lowers health from the age of 25, and picks a cause of death | A cause of death with `default = yes`, plus `death_battle` and `death_siege`, which the code uses by name: [tct_natural_deaths.txt](../mod/common/deathreasons/tct_natural_deaths.txt) |
| **Succession** | Finds heirs, or creates a ruler if there are none | A [succession law](features/laws.md), and a government with `fallback` set: [tct_governments.txt](../mod/common/governments/tct_governments.txt) |
| **Cities and temples** | Finds a new holder when one dies | [Laws](../mod/common/laws/tct_baron_laws.txt) and [selectors](../mod/common/pool_character_selectors/tct_selectors.txt), and a government for each: [city](../mod/common/governments/tct_city_government.txt) and [temple](../mod/common/governments/tct_code_needs.txt) |
| **Child rulers** | Runs a regency | The rule `should_have_diarchy` and the [regency types](../mod/common/diarchies/diarchy_types/tct_code_needs.txt) |
| **Courts and councils** | Creates wanderers from your templates, and appoints councillors | [Templates](features/guests.md), and new courtiers when a court is too small: `tct_fill_the_court` |
| **Wars** | Declares them and adds up the score | `ai_will_do` on each way to end a war, or the computer never ends it: [tct_war_interactions.txt](../mod/common/character_interactions/tct_war_interactions.txt) |
| **Prisoners** | Holds them for ever | Ransom and release [interactions](../mod/common/character_interactions/tct_prison_interactions.txt), and a time limit: `tct_free_old_prisoners` |
| **Size of places** | Drifts to a target | A starting `province_size` in [history](../mod/history/provinces/tct_provinces.txt), and a target from the land and the [main building](../mod/common/buildings/tct_holding_buildings.txt). Without them every place stays at size 1, with no houses around it on the map |
| **Prosperity** | Raises taxes and speeds up innovations | A starting level in [history](../mod/history/titles/tct_titles.txt), and steady growth. Ours comes from the castle. Without them it stays at 0 |
| **County control** | Drifts towards a target | A high enough target. The castle raises it, and [tct_longrun.txt](../mod/common/defines/tct_longrun.txt) speeds up the drift |
| **Factions** | Vassals join and leave them | The [faction](features/factions.md) and its war |
| **Innovations** | Cultures discover them over time | Enough of them to last. We have three, and the second era starts in 1100 |

The three on_actions named above run once a year for every ruler the computer plays. They are in [tct_longrun_on_actions.txt](../mod/common/on_action/tct_longrun_on_actions.txt).

## What stays still in our world

- **Culture and faith do not spread.** Vanilla spreads them with council tasks, which we cleared.
- **Stress stays at zero**, because nothing in our script adds any.
- **Some gold piles up.** There is little to build, and holders of cities and temples have nothing to buy. Vanilla removes some of their gold by script. We don't, because it does no harm.

## What to watch in a long run

1. Is every county held by someone after 50 years?
2. Are most rulers married, and do they have children?
3. Do wars end within about five years?
4. Is anyone deep in debt?
5. Does the number of living characters stay roughly level?

## Test

These are in `mod/tests/tct_longrun_tests.txt`. They test the parts, not 50 years of play.

- `tct_longrun_king_has_domain_limit`: the base numbers are applied
- `tct_longrun_castle_has_main_building`: a castle gets our main building
- `tct_longrun_king_earns_gold_and_has_soldiers`: a king has income and an army
- `tct_longrun_baronies_have_holders`: a city and a temple each have a holder
- `tct_longrun_city_and_temple_have_their_own_laws`: those holders have the right government and succession
- `tct_longrun_single_ruler_marries`: the marriage fallback finds someone
- `tct_longrun_places_start_with_size_and_prosperity`: a castle and its county start with both
- `tct_longrun_court_gets_a_new_courtier`: a new courtier can sit on the council
