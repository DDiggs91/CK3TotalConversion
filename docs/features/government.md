# Custom government

How a ruler governs. The example is close to feudalism, with more vassals, less prestige and an extra council seat.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/governments/tct_governments.txt` | The government |
| `history/titles/tct_titles.txt` | Gives it to every ruler |
| `localization/english/tct_realm_l_english.yml` | Names and descriptions |

## How it fits together

- `mechanic_type` picks one of the game's built-in rule sets.
- `fallback` marks the government the game uses when no other fits. At least one government needs it.
- `flags` turn features on. Vanilla's script looks for its own flags by name.
- `royal_court = any` gives kings and emperors a [royal court](royal-court.md).
- Legitimacy is off, because the content behind it was cleared.
- Our flag `tct_government_has_builder` unlocks the [council position](council-positions.md).

## Other governments

- [Landless adventurers](landless.md) lead a camp and own no land.
- [Administrative realms](administrative.md) appoint governors.

## Make your own

1. Copy the government and choose its rules and flags. `vanilla/game/common/governments/_governments.info` lists them.
2. Add its five texts: the ID, `_adjective`, `_realm`, `_desc` and `_vassals_label`.
3. Add it to `GOVERNMENT_TYPES` in `common/defines/tct_governments.txt`.
4. Set `government` in title history for the rulers who should have it.

## Vanilla parts we kept

- The castle, city and church holdings.

## Stubs

- `common/governments/tct_code_needs.txt` holds seven small governments that the game's code looks up by name. Holders of temples get `theocracy_government`. Nobody can have the others.
- `common/governments/tct_city_government.txt` holds `republic_government`, for holders of cities.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_governments_king_has_ours`: a king has our government and its flag
