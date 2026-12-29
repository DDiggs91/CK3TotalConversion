# Administrative government

Counties become offices that a ruler hands out, instead of land that families inherit. The example lets a ruler switch their realm to this system. Governors are replaced by the best candidate, and families earn influence and spend it to support their own people.

**Status: known crash. It loads, and its tests passed in the game (1.21.2), but long games can still crash once a realm uses it.**

The crash is always at the same address in the game's code, and we don't know the exact cause. The same runs without an administrative realm don't crash. It comes days to two months after a king dies, when the heir already leads a noble family and the dead king's family title goes to a relative without land.

We fixed what we could find, and crashes became rarer. With every realm administrative, the game crashed after 67 years before the fixes, and ran for 236 years after them (one run each). In harder trials, where some families start without land, about half the runs still crash within 200 years. To try it yourself, call `tct_adopt_administration_effect` on a king from `on_game_start_after_lobby`, then let the game run.

No realm starts with this government. Take the decision "Example: Adopt Administration" as an independent duke, king or emperor to see it.

## Files

| File in `mod/` | What it does |
|---|---|
| `common/governments/tct_administrative.txt` | The government |
| `common/decisions/tct_administrative_decisions.txt` | The decision that adopts it |
| `common/scripted_effects/tct_administrative_effects.txt` | Changes a ruler and their vassals together, and founds the noble families |
| `common/on_action/tct_administrative_on_actions.txt` | Gives governors and the top ruler a family title, keeps families in the right realm, and ends the system for rulers who leave it |
| `common/laws/tct_administrative_laws.txt` | Appointment for offices, and the law for family titles |
| `common/law_groups/tct_administrative_law_groups.txt` | The group for laws of a single title |
| `common/succession_appointment/tct_administrative.txt` | Who can become a governor, and how candidates are scored |
| `common/subject_contracts/` (two files named `tct_administrative_...`) | What governors owe, and what a province is for |
| `common/domiciles/types/tct_administrative_estate.txt` | The estate, a noble family's home |
| `common/domiciles/buildings/tct_administrative_estate_buildings.txt` | The house on the estate, which earns influence |
| `common/character_interactions/tct_administrative_interactions.txt` | Support a candidate, and change what a province is for |
| `common/scripted_triggers/tct_administrative_triggers.txt` | Who counts as a governor, and which titles are offices |
| `common/script_values/tct_administrative_values.txt` | Costs, limits and how much a family matters |
| `localization/english/tct_administrative_l_english.yml` | Text |

## How it fits together

- `mechanic_type = administrative` switches on the game's built-in rules. `main_administrative_tier` and `min_appointment_tier` say which titles are offices. Ours are counties, because the map is small.
- **The ruler and their vassals must change together.** A vassal who keeps another government isn't a governor, and their land is still inherited. `tct_adopt_administration_effect` changes them all.
- **Governors can't inherit.** `tct_can_choose_succession` closes the normal [succession laws](laws.md) to them, so they get `tct_appointment_law`. The ruler at the top still passes the realm to an heir.
- `appointment_type` in that law names the rules in `common/succession_appointment`. The candidate with the highest score gets the office. The score is the sum of their skills plus the support others have bought.
- Each house can have one family title, held by its head. The title keeps the family in the game after it loses its office. The estate belongs to it too.
- New governors and the top ruler get a family title too, if their house has none. `tct_check_family_tomorrow` checks this a day after a ruler gains a title or changes liege or government.
- **A family without land must sit directly under the top ruler.** `tct_put_family_under_top_liege_effect` moves it there.
- `admin_allows_holding_multiple_primary_tier_titles = yes` lets a governor hold several counties. Without it, governors kept giving titles up, and the game crashed sooner. A ruler who becomes independent keeps this government only as a duke or higher.
- **`GOVERNMENT_TYPES` in `common/defines/tct_governments.txt` must list every government.** The game reports errors otherwise.
- `domicile_type` in the government names the estate, and the estate's house earns influence. Without the estate, nobody has a regular income of influence.
- `vassal_contract_group` names the contract group. `admin_province_contract` in that group must name `administrative_themes`.

## Make your own

1. To make duchies the offices, change both tiers in the government. Then check `highest_held_title_tier` in the decision and the tiers in the contract and effects.
2. To change who wins an office, edit `candidate_score`. Give each added part a `desc`, which the window shows.
3. For another kind of province, copy `tct_province_trade`. Give it a new `position`, a `flag` and its three texts: the ID, `_short` and `_desc`.
4. To start a realm with this government, set it in title history for the ruler and all their vassals. We haven't tried this. Family titles only come from `tct_found_noble_family_effect`, so run that at the start of the game.

## Vanilla names we kept

The game's code or windows look these up by name:

- `administrative_themes`: what a province is for
- `noble_family_succession_law`: how family titles pass on
- `influence_candidacy_interaction` and `admin_liege_modify_vassal_contract_interaction`: what the windows' buttons do
- `appointment_investment_cap`: the most support one person can give a candidate
- The flags in the government, such as `government_has_influence`. Vanilla's interface looks for them.

The estate's pictures, icons and sounds are vanilla's too.

## What we left out

The treasury, titles with their own soldiers, governor efficiency and the bureaucracy laws. The AI never adopts this government or buys support.

## Test

These are in `mod/tests/tct_administrative_tests.txt`. They change the eastern kingdom for good, and the later ones need the first.

- `tct_administrative_realm_changes_together`: a king and a vassal change government, and the vassal stays a vassal
- `tct_administrative_only_governors_are_appointed`: the king keeps normal inheritance, and the governor gets appointment
- `tct_administrative_families_have_title_and_estate`: a governor's family has both
- `tct_administrative_governor_has_our_contract`: a governor has the example contract
- `tct_administrative_influence_is_gained_and_spent`: influence can go up and down
- `tct_administrative_support_raises_score`: support for a candidate is recorded
- `tct_administrative_decision_is_available`: another king can take the decision
- `tct_administrative_independent_count_leaves`: a governor who becomes independent goes back to the normal government

A test cannot wait for a governor to die. An appointment, the monthly influence and the administration window all need a check in the game.
