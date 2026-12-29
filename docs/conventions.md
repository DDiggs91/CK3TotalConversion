# Conventions

`tools/check.py` enforces the rules marked **(checked)**. It also reports buildings that no district offers, governments missing from the game's list, and cultures that join the first era twice. GitHub runs those checks and the tests of our tools on every push. It can't run ck3-tiger, which needs the game's files, so a green tick there is not a full pass.

## Names

- **Every ID we create starts with `tct_`** ("total conversion template"), for example `tct_brave`. This separates our content from vanilla's and makes it easy to rename with search and replace.
- **Landed titles keep their tier letter first**, because the game reads the tier from it: `k_tct_north`, `c_tct_harbour`.
- **Names shown to the player are plain:** "Example Kingdom", "Example Faith".

| Item | Pattern | Example |
|---|---|---|
| Event namespace | `tct_<topic>` | `tct_court` |
| Event | `<namespace>.<number>`, counting from 1 | `tct_court.1` |
| Historical character | `tct` and four digits | `tct0001` |
| Scripted test | `tct_<feature>_<what it proves>` | `tct_traits_brave_adds_prowess` |
| Province | Numbers from 1, with no gaps: land first, then sea, lakes and impassable land | `1` |

## Files

- Put each file in the folder vanilla uses for that kind of content.
- **New files are named `tct_<topic>`**, for example `mod/common/traits/tct_traits.txt`. **(checked)**
- **A file that replaces a vanilla file keeps vanilla's exact name**, because that is how the game knows to replace it. Its first line must say why it exists: `# Overrides vanilla: <reason>`. **(checked)**
- Files in `mod/map_data/` and `mod/gfx/` are exempt from both rules, because the game expects many fixed names there.
- To drop a whole vanilla folder, use `replace_path` in `mod/descriptor.mod`.
- Files that `tools/trim_vanilla.py` made say so in their first line. Change them by running it again, not by hand.
- Never copy anything from After the End.

## Encoding

- **Script and localization files (`.txt`, `.yml`, `.gui`, `.map`) are UTF-8 with a byte order mark (BOM).** Vanilla's are too. **(checked)** Many editors and most scripts leave the BOM out, so watch for this. It also comes before the first word of the file, so a `sed` pattern that starts with `^` does not match there.
- `descriptor.mod` and `.csv` files have no BOM.
- Line endings are LF.

## Localization

- English text goes in `mod/localization/english/`, in files named `tct_<topic>_l_english.yml`. The first line is `l_english:`. **(checked)**
- Everything a player can see needs a text entry.

## Tests

- Tests use the game's own scripted test format, which is documented in `vanilla/game/tests/_tests.info`. They go in `mod/tests/`.
- The in-game command `scripted_tests tct_` runs only ours.
- ck3-tiger skips the tests folder, so `tools/check.py` rewrites the tests into a form it can read. Problems are reported at their line in the test file. This finds wrong names, but it does not run the tests.
- `python3 tools/try_mod.py --only tests` runs them in the game and names the ones that failed.
- The game logs only failures. `tct_last_test_must_fail` fails on purpose, to prove that the tests ran to the end. Keep its file last.

## Comments

Explain why something is there, or what it links to. Vanilla's `.info` files already explain what each field does, so don't repeat them.
