# The CK3 bridge

The bridge lets an agent in the dev container start CK3 on Windows, run tests and read the results. A small helper runs on Windows and watches `.bridge/` in this repo for requests. The agent sends them with `tools/ck3.py`.

**Status: works with the real game (1.21.2).** Launching, jumping straight into a running game, console commands, logs, screenshots and unattended runs of several hundred years have all been used.

## What the helper can do

| Command | What it does |
|---|---|
| `launch` | Starts CK3 with the template mod, or unmodified |
| `stop` | Closes the game it started |
| `logs` | Copies logs and crash reports written since the last launch |
| `screenshot` | Takes a picture of the game window |
| `test` | Runs a named test from `tests/bridge/` |

It has no way to run other programs or Windows commands. In detail:

- **It only runs while you have it open.** Requests sent while it was closed are deleted when it starts.
- **It only controls a game that it started.** If CK3 is already open, `launch` is refused.
- **It only types into CK3.** It checks that the game is in front before every key, and stops if it isn't.
- **It copes with a frozen game.** A test fails if the game stops responding for 3 minutes, and `stop` can interrupt a test.
- **It closes the game after a time limit**, 30 minutes unless the agent asks for longer. The most it can ask for is 4 hours.
- **It protects your mod list and autosaves.** They are backed up before each launch and put back when the game closes. If that has to wait until a later start, the files it replaces are kept in a `replaced-...` folder next to the helper. Other files, such as game settings and named saves, are not backed up.

## Install (Windows)

1. Look through [windows/ck3-bridge.ps1](windows/ck3-bridge.ps1) and [windows/install.ps1](windows/install.ps1).
2. Open PowerShell in the repo folder and run:

   ```powershell
   powershell -ExecutionPolicy Bypass -File bridge\windows\install.ps1
   ```

3. To let agents run CK3, start Steam, then open `Start CK3 bridge.cmd` in `%LOCALAPPDATA%\CK3Bridge`. Press Ctrl+C in its window to stop. If you close the window instead, your files are put back the next time you open it.

The installer copies the helper out of the repo, so later edits in the repo change nothing until you run it again. It also adds `tct_template.mod` to CK3's mod folder, which points the game at `mod/`. The helper writes that file again before each launch, because the game reads its `replace_path` lines there and not in `mod/descriptor.mod`. Your limits are in `config.json` next to the installed helper. Installing again resets that file.

**To uninstall,** delete `%LOCALAPPDATA%\CK3Bridge`, and `mod\tct_template.mod` in `Documents\Paradox Interactive\Crusader Kings III`.

The game will take over the screen while tests run. Avoid typing while a test is using the console.

## Use (dev container)

```bash
python3 tools/ck3.py status
python3 tools/ck3.py launch --mode play --title k_tct_north
python3 tools/ck3.py test scripted_tests
python3 tools/ck3.py logs
python3 tools/ck3.py stop
```

| Launch mode | What it should do, according to `vanilla/game/_commandline_options.info` |
|---|---|
| `menu` | Open the main menu |
| `play` | Skip the menu and play as the holder of `--title` |
| `history` | Load the game's history, then exit. A quick check for loading errors. |
| `automated` | Run the game's automated test |
| `console` | Run one console command, then exit |

Add `--no-mod` for the unmodified game. `launch` returns as soon as the game starts, so use `status`, `logs` and `screenshot` to see when it has finished loading.

`logs` also sorts the game's error log: errors from our mod, errors the unmodified game is known to report, and the rest. Look at the first and last group. To sort a log again, run `python3 tools/errors.py`. The known errors are listed in [tools/known-game-errors.txt](../tools/known-game-errors.txt).

An error can be ours without naming our files, for example when we removed something the game expects.

### Try the whole mod

```bash
python3 tools/try_mod.py
```

This loads the game's files, then plays as a ruler, then runs our scripted tests. After each step it closes the game and sorts the errors. It stops at the first crash or freeze and still fetches the logs and a picture. Expect about 10 minutes. Use `--only history` for the quickest check.

Each step takes about a minute on a fast PC. If yours needs longer to load, raise `--minutes`.

**The game freezes after running scripted tests.** This happens in 1.21.2 even with a single simple test. The results are already in the log by then, so `try_mod.py` reads them and closes the game.

### Try the windows

```bash
python3 tools/try_windows.py
```

A window can crash the game because it looks up something the mod left out. Nothing shows that until somebody opens the window. This starts the game once and opens them one after another. If one crashes the game, it names the window and how to go on behind it. Name windows to try only those, as in `try_windows.py title_view`.

Five windows are left out because the script can't go on behind them: `lifestyle`, `royal_court`, `barbershop`, `dynasty_legacy_window` and `player_death`. Give the full name of one to open it alone.

Some windows need something to show, such as an accolade, and may crash without it even in the unmodified game. Before you fix one, check that a player can open it that way.

### When the game does not load

If the game crashes or freezes while loading, a vanilla folder that we removed may be the cause. `python3 tools/find_folder.py` puts folders back and tries again until it can name the ones the game needs. One folder takes about ten tries, and each try loads the game.

## Writing a test

A test is a text file in `tests/bridge/`, with one step on each line. The whole file is checked before any of it runs.

| Step | Meaning |
|---|---|
| `console <command>` | Type a console command. Only commands listed in the helper's `config.json` are allowed. |
| `key <key>` | Press `space`, `escape`, or `1` to `5` |
| `wait <seconds>` | Wait, up to 600 seconds. The test fails if the game closes. |
| `screenshot <name>` | Save a picture with the results |

A finished test only means that every step was carried out. Check the logs to see whether the game reported a pass.

## Testing the helper

`bridge/tests/helper_tests.ps1` checks the safety rules without starting CK3. Run it after any change to the helper.
