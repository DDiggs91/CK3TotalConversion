# Schemes

A plan one character carries out over time. The example is a friendly visit that improves someone's opinion of you.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/schemes/scheme_types/tct_schemes.txt` | The scheme |
| `common/character_interactions/tct_interactions.txt` | The menu entry that starts it |
| `events/tct_visit_events.txt` | One event for success and one for failure |
| `common/opinion_modifiers/tct_opinion_modifiers.txt` | The change of opinion |
| `localization/english/tct_gameplay_l_english.yml` | Text |

## How it fits together

- A player can only start a scheme through an interaction.
- `on_phase_completed` rolls against the chance of success, fires one of the events and ends the scheme.
- `is_basic = yes` means no agents and no growth in the chance of success.

## Make your own

1. Copy the scheme, the interaction and both events.
2. Change the skill, the length and the chance of success.
3. Change what happens in the success event.
4. Add the texts for the scheme, the interaction and the events.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_schemes_friendly_visit_can_start`: a ruler can start it against a vassal
