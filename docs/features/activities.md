# Activities

An event that a ruler plans, pays for and invites guests to. The example is a fair at the ruler's capital.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/activities/activity_types/tct_activity_fair.txt` | The fair: who can host it, its price, its phase and its guests |
| `common/activities/guest_invite_rules/tct_invite_rules.txt` | Who is on the guest list |
| `common/activities/intents/tct_intents.txt` | What each person hopes to get out of it |
| `common/activities/pulse_actions/tct_pulse_actions.txt` | A small thing that may happen each week |
| `events/tct_fair_events.txt` | The event when the fair opens |
| `common/opinion_modifiers/tct_opinion_modifiers.txt` | Guests think better of the host |
| `common/event_backgrounds/tct_event_backgrounds.txt` | The background of the window |
| `gfx/interface/icons/activities/`, `gfx/interface/icons/activity_phases/` | Icons, plain colors for now |
| `localization/english/tct_gameplay_l_english.yml` | Text |

## How it fits together

- An activity needs at least one phase. Someone must end the phase, so the host's `on_phase_active` calls `progress_activity_phase_after`. Without it, the fair never ends.
- `on_end` runs for the host and for each guest, so it checks who `this` is.
- Hosts and guests each need a default intent, and it must always be allowed.
- The AI only holds activities whose `ai_will_do` is above 20. That limit is `ACTIVITY_SCORE_THRESHOLD` in vanilla's defines.
- Guests [travel](travel.md) to the fair by themselves. No script moves them. `can_be_activity_guest` in `common/scripted_rules/tct_rules.txt` keeps out anyone who is already on another journey.
- The price is halved by a parameter from a [doctrine](religions.md).

## Make your own

1. Copy the fair and change `is_shown`, `cost` and the phase.
2. For more phases, add blocks with their own `order`.
3. Add icons with the same names as the activity and its phases, and a background with the activity's ID.
4. Add the texts.

## Vanilla parts we kept

- The groups activities are listed in, in `common/activities/activity_group_types/tct_code_needs.txt`. The game's code needs them.
- Some pictures.

## Test

This is in `mod/tests/tct_tests.txt`.

- `tct_activities_king_can_host_a_fair`: a king with enough gold may host one

A test cannot plan an activity, so holding a whole fair needs a check in the game.
