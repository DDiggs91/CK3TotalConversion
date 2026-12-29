# Wars

A casus belli is a reason for war. It says who can be attacked, for what, and what happens at the end. The example lets a ruler conquer a neighbouring county. A second one, for vassals who want to leave a realm, is explained in [Factions](factions.md).

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/casus_belli_types/tct_conquest.txt` | The reason for war |
| `common/casus_belli_types/tct_independence.txt` | The war for independence |
| `common/casus_belli_groups/tct_casus_belli_groups.txt` | Its group, which holds limits shared by several |
| `common/scripted_effects/tct_war_effects.txt` | The truce after a war |
| `common/character_interactions/tct_war_interactions.txt` | Declaring war and making peace |
| `common/ai_war_stances/tct_war_stances.txt` | How a brave computer ruler fights: straight for the enemy's capital |
| `localization/english/tct_basics_l_english.yml` | Names and descriptions |

## How it fits together

- `target_titles` and `target_title_tier` decide what can be fought over.
- `on_victory` hands over the land. The other results only change prestige.
- **War stances** tell the computer what its armies go for first. Vanilla's seven stay, because the game's code uses them by name, and ours is added to them. No scripted test covers ours, and it has not been run in the game yet.
- The game reports an error if any of the four `_desc` fields is missing.
- The interactions use vanilla's IDs. `special_interaction` links each one to the game's own war rules, and `interface` picks its window.

- **Truces are not automatic.** `tct_truce_effect` adds one at the end of every war.
- **Neither are prisoners.** `on_combat_end_winner` in `common/on_action/tct_on_actions.txt` gives each beaten knight and commander a 10% chance to be captured.

## Make your own

1. Copy `tct_conquest` and change its targets, cost and results.
2. Add its texts: the name, the four `_desc` fields, `war_name`, `war_name_base` and `cb_name`.

## Test

This is in `mod/tests/tct_tests.txt`.

- `tct_wars_conquest_can_start`: a king can go to war over a neighbour's county. It does not play the war to its end.
