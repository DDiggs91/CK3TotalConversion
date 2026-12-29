# Start your own mod

How to turn this template into your mod.

**Status: the template loads in the game (1.21.2).** The steps below for renaming and replacing its content have been checked only with the file checker.

## 1. Set up

Follow the [setup steps](../README.md#setup), and check that `python3 tools/check.py` finishes with no problems.

## 2. Choose your prefix

Every ID and file of the template starts with `tct`, so that nothing clashes with the game or other mods. Change it before you add anything:

```bash
python3 tools/rename_mod.py abc "My Mod"            # shows what would change
python3 tools/rename_mod.py abc "My Mod" --apply    # does it
```

Use 2 to 6 small letters. Then run the checks and commit. If you use the bridge, its file `tct_template.mod` keeps its name. The tool does not change `bridge/`, so the examples in its README still say `tct`.

## 3. Replace the content

Work in this order, because each step uses the ones before it. Every feature has a page listing its files and how to make your own. The [feature list](README.md#features) links to them.

1. **Map and titles.** Other files point at provinces and titles, so settle these first.
2. **Cultures and religions.** Characters and provinces need both.
3. **Dynasties, characters and history.** Every county needs a holder at the start date.
4. **Bookmark.** This lets players choose a ruler.
5. **Governments, laws, buildings and soldiers.**
6. **Events, decisions, schemes and lifestyles.** These depend on the rest, and little depends on them.

Keep each example until yours works, then delete it. The checker lists any script that still refers to it, but not leftover text entries.

**To rename one example,** such as `tct_spearmen`:

1. Find every use with `grep -rn tct_spearmen mod docs`. This also finds longer names that contain it, such as `tct_spearmen_flavor`.
2. Change them all: the definition, script, text entries and tests. Rename its pictures too, if they are named after it.
3. Change the name players see, in `mod/localization/english/`.
4. Search for the plain word, here `spearmen`, to find test names and comments.
5. Run the checks. They list uses you missed and missing text.

## 4. Check often

- Run `python3 tools/check.py` after every change. When you add something, it lists most texts and pictures that are still missing, by name. It leaves out optional ones, such as the descriptions of buildings. Copy the wording of the example's entry for each.
- Start the game after every step above. The checker cannot tell whether the game accepts a file.
- Read the error log with `python3 tools/errors.py`. It puts errors from your files first.

## When the game is updated

1. Copy the new game files into `vanilla/`, as in the setup steps.
2. Run `python3 tools/cache_vanilla.py`, then `python3 tools/check.py`.
3. Compare each file in `mod/` whose first line says `# Overrides vanilla:` with the new version, and carry over the changes you need.
4. Update `supported_version` in `mod/descriptor.mod`.
5. Run the unmodified game with `python3 tools/ck3.py launch --no-mod`, and refresh [the list of known errors](../tools/known-game-errors.txt). Then test your mod.
