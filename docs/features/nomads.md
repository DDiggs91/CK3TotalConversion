# Nomads

A nomad ruler lives from a herd instead of taxes. The herd is kept in a yurt, which stands in the realm capital and moves with it. The example lets a ruler become a nomad, sell animals and settle down again.

**Status: loads, and its tests passed in the game (1.21.2). All three realms can be nomads for about 400 years without a crash, and the windows open.** Herd growth has not been tried by hand.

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
| `common/men_at_arms_types/tct_nomad_riders.txt` | `nomadic_riders`: the soldiers the game makes from the herd |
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

- `nomadic_riders`, `nomad_government`, `nomad_holding`, `nomad_holding_district` and `title_type_nomad`: the game's code or files look them up by name.
- The flags in the government, such as `government_is_nomadic`. Vanilla's art and texts look for them.

The yurt's pictures, icons and sounds are vanilla's too.

## The horde must exist

The game makes soldiers from the herd by itself, always of the type `nomadic_riders`. Without that type, nomad armies hold soldiers with no type at all. `debug.log` then shows `null_maa_type`, and the game crashes sooner or later when a nomad ruler dies.

With the type, eight runs of about 400 years were clean. They covered 484 deaths of nomad rulers, because our trial made rulers die young. One more run without it crashed at the same place as before.

## Children who aren't nomads

A ruler's children don't all become nomads with them. A child who lives at another court stays settled, and `required_heir_government_types` keeps settled heirs away from the camps. That child can then inherit the kingdom while a nomad relative gets the camps.

The game logs "unhandled succession order [invalid]" when that relative had no land before. We have not seen it do any harm.

## What we left out

- Migration to another ruler's land. It needs its own war type, and `ai_wants_to_migrate` in `common/scripted_rules/tct_rules.txt` stays off.
- Seasons, confederations, obedience, tributaries, herders, razing and the nomad authority laws.
- Pasture that wears out. Fertility only grows here.

The AI never becomes nomadic.

## Test

These are in `mod/tests/tct_nomad_tests.txt`. The last five use the same count, in this order.

- `tct_nomad_king_can_choose_the_life`: a king can take the decision
- `tct_nomad_choice_changes_ruler_and_land`: the ruler gets the government and a nomad title, and the castle becomes a camp
- `tct_nomad_has_yurt_and_herd`: the yurt comes with its main building and a herd
- `tct_nomad_horde_soldiers_exist`: the ruler can have a regiment of the horde's soldiers
- `tct_nomad_herd_can_shrink`: animals can be taken away
- `tct_nomad_can_settle_down`: the same person gets the castle and the normal government back

A test cannot wait for time to pass. The herd's monthly growth, moving the capital, inheritance, the yurt window and losing all land need a check in the game.
