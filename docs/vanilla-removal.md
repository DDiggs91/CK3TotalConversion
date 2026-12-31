# Removing vanilla content

What can be removed from vanilla, and what has to stay. **Status: the template loads and runs in 1.21.2 with everything below removed.** The numbers in the tables come from desk research.

The desk research comes from two sources, and each misses things the other finds:

- **Simulated removals** with `tools/simulate_removal.py`, which counts broken references between files. It cannot see what the game's own code needs. For example, removing `common/guest_system` breaks no references, but vanilla's notes say the code requires it.
- **Vanilla's own comments**, such as "used in code, do not remove". Developers don't mark everything, so that list is incomplete.

## Main finding: clear everything, then add back

Removing one area at a time is the hard way, because everything left behind still refers to it. Removing all the content together takes most of those references with it.

| Removed | Broken references left |
|---|---|
| Traits only | about 164,000 |
| All content, but keeping the shared script folders (`scripted_effects`, `scripted_triggers`, `script_values` and similar) | about 88,000 |
| All of `common`, `events` and the main `history` folders | about 30,000 |
| All content and shared scripts, but keeping the support folders below | about 24,000 |

Of those 24,000, about 10,000 are in `map_data`, which our own map replaces. Most of the rest are in art files: portraits, icons and the royal court scene.

**Suggested approach:**

1. Keep the support folders.
2. Clear everything else, including the shared scripts.
3. Add back small stubs for what the code, the interface and the art need.
4. Load the game, read the log and repeat.

## Support folders to keep

These hold rules, interface and art settings, not content.

- **Art and interface:** `accolade_icons`, `coat_of_arms`, `combat_effects`, `connection_arrows`, `console_groups`, `defines`, `ethnicities`, `event_2d_effects`, `event_backgrounds`, `event_themes`, `event_transitions`, `game_concepts`, `genes`, `graphical_unit_types`, `holding_sprawl_graphics`, `holding_sprawl_patterns`, `menu_scenes`, `message_filter_types`, `message_group_types`, `modifier_definition_formats`, `modifier_icons`, `morpheme_strip_rules`, `named_colors`, `playable_difficulty_infos`, `portrait_types`, `scripted_animations`, `trade_goods_graphics`
- **Rules:** `ai_goaltypes`, `ai_war_stances`, `casus_belli_groups`, `character_backgrounds`, `character_interaction_categories`, `deathreasons`, `decision_group_types`, `guest_system`, `holdings`, `hook_types`, `law_groups`, `pool_character_selectors`, `raids`, `scripted_lists`, `succession_election`, `suggestions`, `terrain_types`, `title_types`, `vassal_stances`

We have since replaced some of the rules with our own: `guest_system`, `hook_types`, `scripted_lists`, `terrain_types`, `title_types` and `vassal_stances`.

Some of these still mention vanilla content and will need editing. The largest are `coat_of_arms`, `ethnicities`, `trade_goods_graphics`, `terrain_types` and `succession_election`, with 150 to 600 broken references each.

## What the interface needs

With all of `common` except its settings removed, the interface files have about 700 broken references. Most are to these:

| Kind | How many | Examples |
|---|---|---|
| Game concepts | 130 | Solved by keeping `game_concepts` |
| Decisions | 48 | `create_holy_order_decision`, `commission_artifact_decision` |
| Script values | 36 | `ai_men_at_arms_expense_gold_min` |
| Scripted GUIs | 31 | `join_great_holy_war_directed` |
| Custom localization | 21 | `GetCourtPositionConcept` |
| Situation groups | 17 | Large DLC systems |
| Relations | 14 | `friend`, `rival`, `lover`, `guardian` |
| Activity guest groups | 11 | Large DLC systems |

## How the template does it

**Status: loads and runs in the game (1.21.2).**

- [tools/vanilla-keep.txt](../tools/vanilla-keep.txt) lists the folders we keep. It is the current list, and differs a little from the research above.
- `python3 tools/clear_vanilla.py` writes a `replace_path` line to `mod/descriptor.mod` for every other folder in `common`, `events` and `history`. Run it after changing the list, and after every game update.
- Files named `tct_code_needs.txt` hold empty versions of things the game's code looks up by name.
- Some named items have no stub yet: `migration_cb`, `task_accept_culture`, `find_follower_of_faith`, `mandala_capital_01`, the voting threshold law, and the contracts named in the table below. Add them if the game asks for them.
- `common/scripted_rules/tct_rules.txt` answers the 70 yes-or-no questions in vanilla's `00_rules.txt`, such as who can be a knight. Clearing the folder removes the answers.
- Clearing also removes ordinary actions, such as declaring war, marrying and granting titles. The template has small versions of [the most common ones](features/interactions.md). Any others are gone until someone adds them.
- Vanilla's scripts also did quiet work that is easy to miss, such as moving guests between courts and choosing which people to create. The template [does this itself](features/guests.md).
- Some buttons and texts in vanilla's windows look up decisions, relations, scripted GUIs and custom texts by name. The template has stubs for the ordinary windows. Windows of large DLC systems, such as nomads or trade, still refer to things that are gone.
- Royal courts need more than the table below lists: 20 modifiers for being above or below the expected grandeur, the `court_position_liege_score_base_value` script value, the artifact slots of the throne room, and four amenity categories. We also replace two files in `gfx/court_scene/` that asked for cleared content. See [Royal court](features/royal-court.md).
- Vanilla's doctrines are gone too. We wrote [our own](features/religions.md), and nine of them keep a vanilla ID because the religion window looks them up by name.

**If the game does not start,** `python3 tools/find_folder.py` finds the folder it needs by trying again through the [bridge](../bridge/README.md). To keep folders by hand for one run, use `python3 tools/clear_vanilla.py --keep common/traits common/laws`, and run it again without `--keep` afterwards.

With everything cleared, ck3-tiger finds no problems in our files. Vanilla's own leftover files still have about 44,000 broken references, mostly in texts and art. The game itself logs about 1,100 errors while loading, down from 19,000 before we [trimmed the art scripts](#vanillas-art-scripts). None names our files. What is left:

- About 500 are vanilla's English texts mentioning traits, activities and other things that are gone.
- About 130 are army models for cultures we don't have.
- About 100 are names the game's code looks up for systems we left out.
- About 50 are vanilla's raid rules, which we kept as they are.
- The rest are mostly small gaps in vanilla's own files.

**Vanilla's history and landed titles must go together with the map.** With only the map replaced, the game crashes, because vanilla's history names titles that no longer exist.

## Vanilla's art scripts

Vanilla picks clothes, backgrounds, animations and coats of arms with rules such as "if the religion is Christianity, use this picture". Rules about content we dropped log an error each. They were most of the 19,000 errors the game logged while loading.

`python3 tools/trim_vanilla.py` writes a copy of each file in [tools/vanilla-trim.txt](../tools/vanilla-trim.txt) into `mod/`, without the rules that can never apply. Don't edit those copies by hand. Run the tool again:

- after a game update
- after adding content the art should react to, such as a trait with vanilla's name
- after adding an answer to `common/scripted_triggers/tct_portrait_triggers.txt`

That last file answers the questions vanilla's art asks, such as "is this a western noble?". Rules that ask anything else are left out. **To add a clothing style,** give a culture its `clothing_gfx`, add one trigger there, and run the tool.

An unknown rule is not the same as a false one: the game skips the missing question and may use the art anyway.

Four folders ignore `replace_path`: `court_amenities`, `confederation_types`, `house_relation_types` and `ruler_objective_advice_types`. For the first two, empty files with vanilla's names do the job. The other two log only a few errors, so we left them.

## What the game crashes or breaks without

We found each of these by loading the game. Most give no useful error.

| Missing | What happens |
|---|---|
| A type in `common/spiritual_fulfillment` with no `religions` list | Crash as soon as play starts, once a character has a trait their faith calls a virtue or a sin |
| The title `k_papal_state` | Crash when a title's window opens, because the window looks up who holds this title. Ours is empty, in `common/landed_titles/tct_code_needs.txt`. |
| `appointment_title_value` as a block | Crash when a title's window opens. The window shows how this script value is worked out, and a plain `appointment_title_value = 0` has nothing to show. Write `{ value = 0 }`. The interface does the same with about a dozen others, listed at the end of `common/script_values/tct_unused_values.txt`. |
| Any dynasty legacy | Crash when the window of a dynasty, a house or the legacies opens |
| Any epidemic type | The graphics card reports "Failed creating buffer" |
| A main district for each holding | Errors for every holding |
| Your government's name in the define `NGovernment.GOVERNMENT_TYPES` | The game does not accept the government |
| Modifiers named `dungeon` and `house_arrest` | `imprison` fails |
| `common/vassal_stances` and `common/deathreasons` written for vanilla | The game still runs, but they log tens of thousands of errors during play. Ours are small replacements. |
| `death_battle` and `death_siege` in `common/deathreasons` | An error while loading. The code uses both by name. |
| The same kind of law for the ruler and the governors of an administrative realm: `order_of_succession = appointment` | The game crashes after 40 to 200 years. It is most likely when a governor inherits the throne. See [Administrative government](features/administrative.md) |
| The men-at-arms type `nomadic_riders` | Nomad armies hold soldiers with no type, and the game crashes sooner or later when a nomad ruler dies. See [Nomads](features/nomads.md) |
| A usable `grant_title_to_new_random_character_interaction` | Rulers with too many titles try to give one away for ever, with an error each time |
| `common/trigger_localization` and `common/effect_localization` | Tooltips show "BUG: missing localization", so we keep both |

**Search `error.log` for "Failed to cache an item" after a full load.** Each of these lines names something the game's code keeps for itself and couldn't find. We have added small versions of the interactions, opinions, modifiers and contracts on that list. Traits, council tasks and systems the template leaves out are still on it, and we have not seen them cause a crash. Be careful with that judgement: we thought the same of `nomadic_riders`, which turned out to cause one.

Some rules are easy to break when writing your own version:

- Do not use `join_era` for a culture's first era. It has it already.
- A succession law that divides titles can't have `can_title_have`.
- In `run_interaction`, `send_threshold` must be lower than `execute_threshold`, such as `decline` and `accept`.

## Scripted lists

`common/scripted_lists` holds named filters, such as `powerful_vassal`, which gives script the words `any_powerful_vassal` and `every_powerful_vassal`. We looked for all seven of vanilla's:

- **Script and interface files we keep:** none use them.
- **Our own files:** none used them.
- **Texts:** a few English texts have names like `custom.every_held_county`. They are only labels, and do not need the list.
- **The game's code:** the files don't mark any as needed. The game loads and runs for over 200 years without them, and reports nothing missing.

So we dropped all seven. Our own example is `tct_landed_vassal`, which the fair uses to decide whom to invite.

## Easiest to remove

Removing any one of these broke at most one reference: `accolade_icons`, `accolade_names`, `ai_goaltypes`, `bookmarks`, `combat_phase_events`, `confederation_aspirations`, `connection_arrows`, `console_groups`, `courtier_guest_management`, `dynasty_house_mottos`, `effect_localization`, `flavorization`, `graphical_unit_types`, `guest_system`, `holding_sprawl_graphics`, `holy_orders`, `menu_scenes`, `modifier_icons`, `morpheme_strip_rules`, `province_terrain`, `ruler_objective_advice_types`, `scripted_costs`, `suggestions`, `tutorial_lessons`, and `history/cultures`, `history/provinces` and `history/titles`.

That does not mean they are safe. The code may still need them, as with `guest_system`.

## Marked as needed by the game's code

Vanilla's comments say the code refers to these 118 items by name. The template covers most of them already. Expect each to need at least a stub with the same name, unless a test in the game shows otherwise. Vanilla's `_scripted_character_templates.info`, `_character_backgrounds.info` and `_guest_system.info` add that `herder_character`, the `commander` background and both guest system keys are required.

| File | Items |
|---|---|
| `common/activities/activity_group_types/00_activity_group_types.txt` | `joinable`, `invitations`, `grand`, `activities`, `unavailable`, `debug` |
| `common/ai_war_stances/00_ai_war_stances.txt` | *(every stance in the file)* |
| `common/buildings/tgp_great_project_buildings.txt` | `mandala_capital_01` |
| `common/casus_belli_types/09_mpo_wars.txt` | `migration_cb` |
| `common/character_interactions/00_alliance.txt` | `join_vassal_war_interaction` |
| `common/character_interactions/00_education_interactions.txt` | `offer_ward_interaction` |
| `common/character_interactions/00_grant_titles_interaction.txt` | `grant_title_to_new_random_character_interaction` |
| `common/character_interactions/00_heir.txt` | `designate_heir_interaction` |
| `common/character_interactions/00_marriage_interactions.txt` | `marry_off_interaction` |
| `common/character_interactions/00_religious_interactions.txt` | `hof_redirect_great_holy_war_interaction` |
| `common/character_interactions/00_tributary_interactions.txt` | `cease_paying_tribute_interaction` |
| `common/character_interactions/06_ep3_interactions.txt` | `support_candidacy_interaction`, `demand_admin_interaction`, `request_ally_title_troops_interaction` |
| `common/character_interactions/10_tgp_interactions.txt` | `request_great_project_contribution_interaction`, `create_ceremonial_claimant_faction_against_interaction` |
| `common/character_interactions/gdp_merchant_sponsor_construction_interaction.txt` | `merchant_sponsor_construction_interaction` |
| `common/council_tasks/00_steward_tasks.txt` | `task_accept_culture` |
| `common/diarchies/diarchy_types/00_regencies.txt` | `temporary_regency`, `regency` |
| `common/event_backgrounds/01_event_backgrounds.txt` | `study` |
| `common/governments/00_government_types.txt` | `feudal_government`, `mercenary_government`, `holy_order_government`, `landless_adventurer_government`, `nomad_government`, `herder_government`, `merchant_government` |
| `common/governments/02_theocratic_government_types.txt` | `theocracy_government` |
| `common/holding_sprawl_graphics/00_holding_sprawl_graphics.txt` | `default` |
| `common/laws/04_republic_laws.txt` | `republic_assembly_voting_thresholds_simple_majority` |
| `common/message_group_types/00_message_group_types.txt` | `default` |
| `common/modifiers/00_basic_modifiers.txt` | *(not marked, but the file holds the base numbers for every character, county and province; see [Keeping a world going](long-run.md))* |
| `common/modifiers/00_province_modifiers.txt` | `recently_looted_modifier`, `recently_bartered_modifier` |
| `common/modifiers/01_court_grandeur_modifiers.txt` | `court_grandeur_level_0` |
| `common/modifiers/trade_good_price_modifiers.txt` | `trade_good_wood_buy_price_add_modifier` |
| `common/on_action/dlc/pam/pam_on_actions.txt` | `on_rite_yearly`, `on_clerical_region_faith_mismatch`, `on_challenger_removed` |
| `common/opinion_modifiers/00_intrigue_scheme_opinions.txt` | `scheming_against_me` |
| `common/pool_character_selectors/00_clergy.txt` | `pool_theocratic_succession` |
| `common/roads/road_modifiers/00_road_modifiers.txt` | `road_modifiers_default` |
| `common/schemes/scheme_types/find_follower_of_faith.txt` | `find_follower_of_faith` |
| `common/script_values/00_ai_values.txt` | `ai_men_at_arms_expense_gold_min`, `ai_men_at_arms_expense_gold_ideal`, `ai_men_at_arms_expense_gold_max`, `ai_men_at_arms_expense_prestige_min`, `ai_men_at_arms_expense_prestige_ideal`, `ai_men_at_arms_expense_prestige_max`, `ai_men_at_arms_expense_herd_min`, `ai_men_at_arms_expense_herd_ideal`, `ai_men_at_arms_expense_herd_max`, `ai_men_at_arms_expense_treasury_min`, `ai_men_at_arms_expense_treasury_ideal`, `ai_men_at_arms_expense_treasury_max`, `ai_men_at_arms_expense_barter_goods_min`, `ai_men_at_arms_expense_barter_goods_ideal`, `ai_men_at_arms_expense_barter_goods_max` |
| `common/script_values/00_character_legacy_values.txt` | `legacy_score` |
| `common/script_values/00_court_amenities_values.txt` | `court_amenity_cooldown_months` |
| `common/script_values/00_culture_values.txt` | `court_language_ai_score` |
| `common/script_values/00_ep1_script_values.txt` | `court_grandeur_minimum_expected_value`, `court_grandeur_level_difference_modifier_multiplier` |
| `common/script_values/00_title_tiers_values.txt` | `create_title_counties_percentage`, `usurp_title_counties_percentage` |
| `common/script_values/01_dynamic_values.txt` | `battle_winner_gold_gain`, `battle_winner_prestige_gain`, `battle_winner_piety_gain`, `random_ruler_chance_for_female`, `random_theocratic_ruler_chance_for_female`, `num_perk_points` |
| `common/script_values/02_religion_values.txt` | `great_holy_war_target_kingdom_weight`, `ghw_score_mult`, `ghw_max_score_percentage`, `ghw_war_start_handout_percentage`, `holy_war_defensive_join_value` |
| `common/script_values/07_ep3_values.txt` | `ep3_hire_laamp_mercs_cost_value`, `administrative_house_power_score` |
| `common/script_values/09_mpo_values.txt` | `initial_nomad_herd`, `obedience_threshold`, `obedience_value` |
| `common/script_values/pam_values.txt` | `gain_personal_tenet_sf_change`, `lose_personal_tenet_sf_change`, `activity_tenet_pick_score`, `activity_doctrine_pick_score` |
| `common/script_values/tgp_mandala_values.txt` | `mandala_radiance_value` |
| `common/script_values/tgp_values.txt` | `movement_power_character_individual_merit_value` |
| `common/scripted_character_templates/09_mpo_character_templates.txt` | `herder_character` |
| `common/scripted_effects/10_dlc_tgp_korea_scripted_effects.txt` | `tgp_create_meritocratic_ruling_regent_title_effect` |
| `common/scripted_effects/11_dlc_pam_scripted_effects.txt` | `head_of_faith_set_up_change_core_tenet_effect` |
| `common/scripted_effects/gdp_merchant_scripted_effects.txt` | `trade_route_edited_summary_effect` |
| `common/scripted_relations/00_scripted_relations.txt` | `guardian` |
| `common/scripted_rules/00_rules.txt` | `should_have_diarchy` |
| `common/scripted_triggers/00_diarchy_scripted_triggers.txt` | `is_diarch_valid_trigger`, `is_diarch_able_trigger` |
| `common/situation/situation_group_types/00_situation_group_types.txt` | `major`, `struggles`, `minor`, `debug` |
| `common/subject_contracts/contracts/administrative.txt` | `administrative_themes` |
| `common/subject_contracts/contracts/celestial.txt` | `celestial_provinces` |
| `common/subject_contracts/contracts/japan_administrative.txt` | `japan_administrative_provinces` |
| `common/subject_contracts/contracts/meritocratic.txt` | `meritocratic_provinces` |
| `common/subject_contracts/contracts/special_contracts.txt` | `suzerain_war_participation_guarantee`, `mandala_suzerain_war_participation_guarantee` |
| `common/title_types/00_title_types.txt` | `title_type_default_static`, `title_type_default_dynamic`, `title_type_mercenary_company`, `title_type_holy_order`, `title_type_landless_adventurer`, `title_type_nomad`, `title_type_noble_family` |
| `common/trade_goods_graphics/00_trade_goods_graphics.txt` | `default` |

Some of these belong to large DLC systems, such as nomads, trade and the mandala governments. Turning a system off may still mean keeping its named items as stubs.

## Next steps, in the game

1. Clear everything except the support folders and see whether the game gets as far as the main menu.
2. Add stubs for the items above until it does.
3. Record which stubs turned out to be needed.
