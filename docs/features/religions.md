# Religions

The example has two religions, with one faith in each.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/religion/religion_family_types/tct_religion_families.txt` | The family both belong to |
| `common/religion/religion_types/tct_religions.txt` | The religions: doctrines, virtues, sins and vocabulary |
| `common/religion/faith_types/tct_faiths.txt` | The faiths and their holy sites |
| `common/religion/rite_types/tct_rites.txt` | The main rite of each faith, with its three tenets |
| `common/religion/tenet_types/tct_tenets.txt` | Four tenets |
| `common/religion/holy_site_types/tct_holy_sites.txt` | Four holy sites |
| `localization/english/tct_religion_l_english.yml` | Names and descriptions |

## How it fits together

- The levels are family > religion > faith > rite. Older guides leave out the rite, which is where tenets now go.
- A holy site names a county, and a faith lists the site as eminent or ordinary. Never list one as both.
- The long `localization` block in each religion gives vanilla's texts their words for gods, priests and temples.

## Make your own

1. For a new faith, copy one and its main rite. Pick three tenets.
2. For a new religion, copy one with its whole `localization` block, and choose its doctrines.
3. Set the faith on some provinces and characters.

## Vanilla parts we kept

- All doctrines, because they switch vanilla's religion rules on and off.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_religions_faith_has_our_tenets`: a character follows our faith and its rite has our tenet
