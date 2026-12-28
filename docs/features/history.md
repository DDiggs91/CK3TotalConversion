# Title and province history

Who holds each title, and what each county is like, when the game starts.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `history/titles/tct_titles.txt` | Holders, lieges and governments |
| `history/provinces/tct_provinces.txt` | Culture, faith, holdings and starting districts |
| `history/cultures/tct_*.txt` | Which era and innovations each culture starts with |

## How it fits together

- Entries apply when their date is on or before the start date, 1000.1.1.
- A holder must be alive on the start date. If not, the title passes to an heir.
- Set culture and faith only on the county capital, which is the first barony in the county.
- A file in `history/cultures/` must have the same name as its culture.
- A title with no holder does not exist yet. Our empire is one.

## Make your own

1. For a title, add a block with a date and a `holder`. Add a `liege` to make the holder a vassal.
2. For a province, add its number with a `holding`, and a culture and faith if it is a county capital.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_history_vassal_serves_king`: a count holds their county under the right king
- `tct_history_province_culture_and_faith`: a county has the right culture and faith
- `tct_map_terrain_is_set`: a province has the terrain we gave it
