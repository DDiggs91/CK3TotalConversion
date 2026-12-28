# Religions

The example has two religions, with one faith in each, and our own set of doctrines.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/religion/religion_family_types/tct_religion_families.txt` | The family both belong to |
| `common/religion/religion_types/tct_religions.txt` | The religions: doctrines, virtues, sins and vocabulary |
| `common/religion/faith_types/tct_faiths.txt` | The faiths and their holy sites |
| `common/religion/rite_types/tct_rites.txt` | The main rite of each faith, with its three tenets |
| `common/religion/tenet_types/tct_tenets.txt` | Four tenets |
| `common/religion/doctrine_types/tct_doctrines.txt` | The doctrines |
| `common/religion/doctrine_group_types/tct_doctrine_groups.txt` | The groups they belong to. A religion takes one from each. |
| `common/religion/doctrine_category_types/tct_doctrine_categories.txt` | The headings the groups are listed under |
| `common/religion/holy_site_types/tct_holy_sites.txt` | Four holy sites |
| `localization/english/tct_religion_l_english.yml` | Names and descriptions |

## How it fits together

- The levels are family > religion > faith > rite. Older guides leave out the rite, which is where tenets now go.
- A doctrine can work in three ways, and the examples show each one:
  - `special_parameters` set the game's own rules, such as how many spouses are allowed or how faiths see each other.
  - `character_modifier` changes everyone who follows the faith.
  - `parameters` are switches that only do something where our script checks them. `tct_cheap_fairs` halves the price of the [fair](activities.md).
- A holy site names a county, and a faith lists the site as eminent or ordinary. Never list one as both.
- A site's `faith_character_modifier` only works where the site is eminent. `county_holder_character_modifier` works for ordinary sites too, but only for the holder of the county.
- The long `localization` block in each religion gives vanilla's texts their words for gods, priests and temples.

## Make your own

1. For a new faith, copy one and its main rite. Make each point to the other, and pick three tenets.
2. For a new religion, copy one with its whole `localization` block, and choose one doctrine from each group.
3. For a new doctrine, copy one in the same group, give it the next `index`, and add its `_name` and `_desc` texts.
4. Set the faith on some provinces and characters.
5. Add five texts for each new religion, faith and rite: the ID, `_adj`, `_adherent`, `_adherent_plural` and `_desc`.

## Vanilla parts we kept

- No vanilla doctrines. Nine of ours keep a vanilla ID, such as `doctrine_no_head`, because the religion window looks them up by name.
- Vanilla has many more doctrines, for crimes, divorce, kinship and pilgrimage. Most only switched on script that we removed. Add your own when you add the feature that needs one.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_religions_faith_has_our_tenets`: a character follows our faith and its rite has our tenet
- `tct_religions_rite_has_our_doctrines`: a rite has our doctrine and its parameter
