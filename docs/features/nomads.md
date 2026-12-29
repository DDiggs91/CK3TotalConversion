# Nomads

A nomad ruler lives from a herd instead of taxes. The herd is kept in a yurt, which stands in the realm capital and moves with it. The example lets a ruler become a nomad, sell animals and settle down again.

**Status: known crash. It loads, its tests passed in the game (1.21.2) and the windows open, but long games can crash when a nomad ruler dies.** Herd growth has not been tried by hand.

No realm starts with this government. Take the decision "Example: Become a Nomad" as an independent ruler to see it. It needs the Khans of the Steppe DLC.

## Files

| File in `mod/` | What it does |
|---|---|
| `common/governments/tct_nomad_government.txt` | The government |
| `common/domiciles/types/tct_nomad_yurt.txt` | The yurt, which stores the herd |
| `common/domiciles/buildings/tct_nomad_yurt_buildings.txt` | The main yurt, and one that makes room for more animals |
| `common/decisions/tct_nomad_decisions.txt` | Become a nomad, settle down, and sell animals |
| `common/scripted_effects/tct_nomad_effects.txt` | The steps that start and end nomad life |
| `common/on_action/tct_nomad_on_actions.txt` | Cleans up when a nomad changes government or loses land, and when a settled ruler gains a camp |
| `common/holdings/00_holdings.txt` | `nomad_holding`: the camp that replaces a castle |
| `common/buildings/tct_holding_buildings.txt` | `tct_nomad_1`: the main building of that camp |
| `localization/english/tct_nomad_l_english.yml` | Text |

## How it fits together

- **The land changes before the government does.** `primary_holding` in the government is `nomad_holding`, and nomads can't use castles. `tct_become_nomad_effect` therefore turns the ruler's own counties into camps first. Their old buildings are lost.
- `domicile_type` in the government names the yurt. `herd = yes` in the yurt is what stores the herd. Without a yurt there is no herd.
- `uses_county_fertility` makes land feed the herd. The starting fertility is `county_fertility` in each [terrain type](terrain.md), and `tct_nomad_1` makes it grow.
- **The herd is a currency.** `herd` works in any cost, as in `tct_sell_animals_decision` and `tct_yurt_herders`. In an effect, use `domicile = { change_herd = 100 }`.
- Each nomad has a nomad title, which stands for the people and not for land. `tct_stopped_being_nomad` destroys it a day after its holder changes government.
- Nomads have their own [succession law](laws.md), `single_heir_succession_kurultai_law` in `common/laws/tct_nomad_laws.txt`. The game's code looks it up by that name. `required_heir_government_types` in the holding limits who can inherit a camp, and `use_as_base_on_landed` gives an heir without land the same government.
- Only the ruler changes. Vassals stay settled, and so do counties that a nomad conquers later.
- A nomad can't become an adventurer by decision, and has to settle down first. A player who loses all land still gets a camp, as described in [Landless adventurers](landless.md).

## Make your own

1. For a new yurt building, copy `tct_yurt_herders` and give it a new ID. Add the texts `<ID>_domicile_building` and `<ID>_domicile_building_desc`. For more buildings at once, raise `base_external_slots` and add a slot with a position.
2. To change who may become a nomad, edit `is_shown` in the decision.
3. To start a realm as nomads, set the government in title history and `nomad_holding` in province history. We haven't tried this.

## Vanilla names we kept

- `nomad_government`, `nomad_holding`, `nomad_holding_district` and `title_type_nomad`: the game's code or files look them up by name.
- The flags in the government, such as `government_is_nomadic`. Vanilla's art and texts look for them.

The yurt's pictures, icons and sounds are vanilla's too.

## Known problem

**Long games can crash when a nomad ruler dies.** With all three realms as nomads, two of our seven latest runs crashed, after 23 and 36 years. The other five ran for over 200 years. It is always at the same address in the game's code, in the moment the heir takes over.

Before that, all six comparable runs crashed. What helped was making the scripts in `tct_nomad_on_actions.txt` wait a day before they change a title. We have not found the rest of the cause. One lead: a single run without `required_heir_government_types` in `nomad_holding` did not crash.

The game also still logs "unhandled succession order [invalid]" at some of these deaths.

## What we left out

- Migration to another ruler's land. It needs its own war type, and `ai_wants_to_migrate` in `common/scripted_rules/tct_rules.txt` stays off.
- Seasons, confederations, obedience, tributaries, herders, razing, horde soldiers and the nomad authority laws.
- Pasture that wears out. Fertility only grows here.

The AI never becomes nomadic.

## Test

These are in `mod/tests/tct_nomad_tests.txt`. The last four use the same count, in this order.

- `tct_nomad_king_can_choose_the_life`: a king can take the decision
- `tct_nomad_choice_changes_ruler_and_land`: the ruler gets the government and a nomad title, and the castle becomes a camp
- `tct_nomad_has_yurt_and_herd`: the yurt comes with its main building and a herd
- `tct_nomad_herd_can_shrink`: animals can be taken away
- `tct_nomad_can_settle_down`: the same person gets the castle and the normal government back

A test cannot wait for time to pass. The herd's monthly growth, moving the capital, inheritance, the yurt window and losing all land need a check in the game.
