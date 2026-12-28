# Factions

Vassals who dislike their liege join forces. Once they are strong enough, they send a demand. In the example they want to leave the realm, and a refusal starts a war.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/factions/tct_factions.txt` | The faction: who joins, and when it makes its demand |
| `events/tct_faction_events.txt` | The demand, and the liege's answer |
| `common/casus_belli_types/tct_independence.txt` | The war that follows a refusal |
| `common/scripted_effects/tct_war_effects.txt` | `tct_break_up_faction_effect`, which ends a beaten faction |
| `common/scripted_effects/tct_realm_effects.txt` | `tct_leave_liege_effect`, which moves a vassal out of the realm |
| `common/scripted_rules/tct_rules.txt` | `passes_faction_hard_block`, which limits every faction |
| `localization/english/tct_politics_l_english.yml` | Names and descriptions |

## How it fits together

- `ai_create_score` and `ai_join_score` decide what computer-controlled vassals do. Ours depend only on their opinion of the liege.
- `power_threshold` is how strong the faction must be compared with the liege. Above it, `discontent_progress` fills a bar. When the bar is full, `demand` can run.
- `demand` only sends the event. The event must then either call `faction_start_war` or remove the faction with `destroy_faction`.
- Vassals change liege inside a `create_title_and_vassal_change` block, which must end with `resolve_title_and_vassal_change`.
- When a faction loses or gives up its war, `tct_break_up_faction_effect` ends it and keeps its members out of factions for ten years. Otherwise they would rebel again at once.
- The same war starts when a vassal refuses to give up a title. See [Character interactions](interactions.md).

## Make your own

1. Copy the faction and set who can join, and why they would.
2. Write its demand event, with one option for each answer.
3. Give it a war whose group has `can_only_start_via_script = yes`, so that nobody can declare it from the war window.
4. Add the texts: `<id>`, `<id>_desc` and `<id>_short_effect_desc`.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_factions_vassal_can_start_one`: a vassal can start the faction
- `tct_factions_vassal_can_leave_the_realm`: leaving the liege makes the vassal independent
