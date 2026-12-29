# Laws and vassal contracts

Laws are rules a ruler sets for the whole realm. Contracts set what each vassal owes. The examples are two ways to inherit, one gender law, one army law and one contract with three levels.

**Status: works in the game (1.21.2). It loads, and its tests passed there.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/law_groups/tct_law_groups.txt` | The groups. A ruler has one law from each. |
| `common/laws/tct_laws.txt` | The laws |
| `common/laws/tct_baron_laws.txt` | How cities and temples pass on |
| `common/subject_contracts/contracts/tct_contracts.txt` | The contract and its levels |
| `common/subject_contracts/groups/tct_contract_groups.txt` | The set of contracts a government uses |
| `localization/english/tct_basics_l_english.yml` | Names and descriptions |

## How it fits together

- Every ruler needs a law that says who inherits. `should_start_with` hands it out at the start of the game.
- The AI only passes a law whose `ai_will_do` is above 0. Here that is only the larger army, during a war.
- The `succession` block picks one of the game's own ways to inherit. Its options are listed in vanilla's `_laws.info`.
- Our government names the contract group in `vassal_contract_group`.

## Make your own

1. Copy a law, give it its own `index`, and put it in a group. The laws in `tct_baron_laws.txt`, `tct_landless_laws.txt` and `tct_administrative_laws.txt` use some numbers already.
2. Set `can_have` for who may use it, and `pass_cost` for what it costs.
3. Add its name, and `<id>_effects` for the description.

## Vanilla parts we kept

- The group names `succession_order_laws` and `succession_gender_laws`.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_laws_rulers_start_with_ours`: a ruler starts with the laws we chose
- `tct_laws_army_law_can_change`: changing a law replaces the old one
