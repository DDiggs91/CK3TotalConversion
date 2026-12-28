# Bookmark and start date

The entry in the New Game screen. The example is one bookmark that starts on 1000.1.1.

**Status: drafted. It passes the file checks, but it has not been loaded in the game and its tests have not been run.**

## Files

| File in `mod/` | What it does |
|---|---|
| `common/bookmarks/groups/tct_bookmark_groups.txt` | The group, with its start date |
| `common/bookmarks/bookmarks/tct_bookmarks.txt` | The bookmark |
| `gfx/interface/bookmarks/tct_bookmark.dds` | Background picture, a plain color for now |
| `gfx/interface/bookmarks/start_buttons/tct_bookmark.dds` | Start button picture |
| `gfx/interface/icons/bookmark_buttons/tct_bookmark.dds` | Bookmark button picture |
| `localization/english/tct_bookmarks_l_english.yml` | Names |

## How it fits together

- The pictures must have the same name as the bookmark.
- No rulers are featured yet, so the player has to pick one from the map. **A featured ruler needs a portrait file, and ck3-tiger warns that the game crashes without one.** Only the game can make these files.

## Make your own

1. Add a bookmark with a date, a group and three pictures. It can use our group or one of its own.
2. To feature a ruler, add a `character` block as described in `vanilla/game/common/bookmarks/bookmarks/_bookmarks.info`.
3. Start a game on that date and use the console command `dump_bookmark_portraits`. Copy the files it writes to `mod/common/bookmark_portraits/`.

## Test

These are in `mod/tests/tct_tests.txt`.

- `tct_titles_kingdom_has_holder`: the game started with our rulers. No test covers the New Game screen itself.
