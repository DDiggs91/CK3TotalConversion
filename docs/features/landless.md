# Landless adventurers

A ruler without land leads a travelling camp instead of a realm. The example lets a ruler give up their land, move the camp, do paid work for other rulers and buy a county to settle down again.

**Status: loads, and its tests passed in the game (1.21.2). The windows open for an adventurer without a crash. Moving a camp and buying land have not been tried by hand.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/governments/tct_landless_government.txt` | The government of anyone who leads a camp |
| `common/laws/tct_landless_laws.txt` | Who inherits the camp |
| `common/domiciles/types/tct_landless_camp.txt` | The camp: how it travels, and its building slots |
| `common/domiciles/buildings/tct_landless_camp_buildings.txt` | A main tent and two other camp buildings |
| `common/task_contracts/tct_landless_contracts.txt` | Paid work, and its rewards |
| `common/decisions/tct_landless_decisions.txt` | Become an adventurer, and buy provisions |
| `common/character_interactions/tct_landless_interactions.txt` | Buy a county from a duke, king or emperor |
| `common/scripted_effects/tct_landless_effects.txt` | The steps that start and end a camp |
| `common/on_action/tct_landless_on_actions.txt` | What happens when land is lost or gained, when the camp arrives, and once a year |
| `common/scripted_rules/tct_rules.txt` | `can_move_domicile`: who may move a camp, and where to |
| `common/script_values/tct_landless_values.txt` | The price of a county |
| `common/modifiers/tct_landless_modifiers.txt`, `common/opinion_modifiers/tct_landless_opinions.txt` | A hungry camp, and what employers think of the work |
| `events/tct_landless_events.txt` | Losing your land, and doing the work |
| `localization/english/tct_landless_l_english.yml` | Text |

## How it fits together

- **The order matters when a camp starts.** `tct_become_adventurer_effect` creates the camp title first, because the government requires one. It then changes the government, and the camp itself comes with that.
- `create_adventurer_title` makes a title of the type `title_type_landless_adventurer`, which can only belong to someone without land. The variable `tct_is_camp` is how our own script recognises it.
- `domicile_type` in the government names the camp. `allowed_for_character` in the camp checks the government's flag. If they don't match, there is no camp.
- `landless_playable = yes` lets a player go on without land. Without it, losing your last county ends the game.
- Losing all land has the same result as the decision. A player gets a camp at once, then an event asks whether to go on. Computer rulers have a 25% chance to become adventurers.
- **The game doesn't create contracts by itself.** `tct_find_contracts_effect` asks for one when the camp starts, when it arrives somewhere, and once a year, for up to three at a time. Each move withdraws offers that are now too far away, so that new ones can take their place.
- `complete_task_contract` ends a contract with one of the names in its `task_contract_reward`. Ours are `success` and `failure`.
- Moving uses up provisions. A camp that arrives with none gets `tct_hungry_camp_modifier`.
- An adventurer who gains land in any way goes back to `tct_council_government`, or becomes a governor if the new liege is [administrative](administrative.md). `tct_adventurer_settles` does this.
- Computer camps end after three leaders, so that they don't pile up.
- `tct_can_choose_succession` closes the normal succession laws to adventurers, and `tct_camp_law` allows nobody else. See [Laws](laws.md).

## Make your own

1. For a new camp building, copy `tct_camp_supply_tent` and give it a new ID. Add the texts `<ID>_domicile_building` and `<ID>_domicile_building_desc`. For more buildings at once, raise `base_external_slots` and add a slot with a position.
2. For new work, copy `tct_repair_work`. Keep the group `tct_work_contracts`, so that `tct_find_contracts_effect` finds it. Give it its own event, and end the contract in every option.
3. To change who may become an adventurer, edit `is_shown` and `is_valid` in the decision.

## DLC

This needs Roads to Power. The script checks `has_dlc_feature = landless_adventurer`, because giving up your land without it would end the game.

## Vanilla names we kept

- `landless_adventurer_government`: the game's code looks it up by this name.
- `title_type_landless_adventurer`: the same. It is in `common/title_types/tct_title_types.txt`.
- `government_is_landless_adventurer`: this flag lets vanilla's windows and art recognise adventurers.

The camp's pictures, icons and sounds are vanilla's too.

## Test

These are in `mod/tests/tct_landless_tests.txt`.

- `tct_landless_ruler_can_choose_the_life`: a count can take the decision
- `tct_landless_choice_makes_an_adventurer`: doing so gives the land away, and gives a camp with provisions
- `tct_landless_contract_can_succeed`: good work is paid, and pleases the employer
- `tct_landless_contract_can_fail`: bad work annoys the employer
- `tct_landless_adventurer_can_settle`: the same person gets the county back, which ends the camp and restores the normal government

A test cannot wait for the camp to travel. Moving it, the hungry camp, the camp window, buying land and playing on after losing your land all need a check in the game.
