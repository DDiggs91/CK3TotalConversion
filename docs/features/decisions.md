# Decisions

Actions a ruler can take from the decisions list. The example costs gold and gives piety and a trait.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/decisions/tct_decisions.txt` | `tct_pilgrim_road_decision` |
| `localization/english/tct_gameplay_l_english.yml` | Text |

## How it fits together

- `is_shown` decides whether it is listed, and `is_valid` whether it can be taken.
- It gives the trait `tct_traveler`, and more experience in it each time.
- Without `ai_check_interval` and `ai_will_do`, the AI never takes it.

## Make your own

1. Copy the decision and change its conditions, cost and effect.
2. Add four text entries: the ID, `_desc`, `_tooltip` and `_confirm`.

To offer it only to rulers who own a building, add this to `is_shown`. It also accepts higher levels of the building:

```
any_directly_owned_province = { has_building_or_higher = tct_workshop_1 }
```

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_decisions_pilgrim_road_is_available`: a ruler with enough gold can take it
