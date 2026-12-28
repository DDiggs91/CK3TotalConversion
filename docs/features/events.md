# Events

Pop-ups that tell a story and offer choices. The example asks what to do with a good harvest.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `events/tct_harvest_events.txt` | The event |
| `common/on_action/tct_on_actions.txt` | Fires it: a 25% chance each year for every count or higher |
| `common/modifiers/tct_modifiers.txt` | The bonus from each choice |
| `localization/english/tct_gameplay_l_english.yml` | Text |

## How it fits together

- An event does nothing until something fires it: an on_action, a decision, a scheme or another event.
- `namespace` at the top of the file must match the start of each event ID.
- Adding `on_actions` to a vanilla on_action adds to its list and does not replace it.
- `cooldown` stops the same ruler from seeing it again for five years.

## Make your own

1. Copy the event and give it the next number.
2. Add text for the title, the description and each option.
3. Add it to `random_events` in `tct_yearly`, or fire it with `trigger_event`.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_events_harvest_modifier_applies`: the event's bonus can be applied. A test cannot click an option.
