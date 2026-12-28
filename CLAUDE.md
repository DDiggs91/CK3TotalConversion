# Agent guide

This repo is a template for total conversion mods for Crusader Kings III. Its readers are modders and their agents, so clear examples matter more than clever ones.

**Read first:** [PLAN.md](PLAN.md) for scope, decisions and the current phase, then [docs/conventions.md](docs/conventions.md).

**Current phase:** Phase 2 (the bridge). The bridge can launch the game, jump into a running game, and fetch logs and screenshots. Console commands and unattended runs are still being proven.

Drafts of the map and every feature are on the branch `realm-and-gameplay`, which includes `first-map` and `people-and-society`. The branch `clear-vanilla` builds on it and also removes vanilla's content. They pass the file checks but have never been loaded in the game. Load them in that order, and merge each one only after it loads.

## Looking things up

- **`vanilla/game/` is the authority on syntax.** CK3 changes often, so look things up here instead of relying on memory or the web.
- Most vanilla folders contain a `_<name>.info` file documenting every field. Read it before writing that kind of content.
- `vanilla/game/_commandline_options.info` lists the launch options. `vanilla/game/tests/_tests.info` documents scripted tests.
- `ate/` is the After the End mod. Use it only to see how a large conversion is organised. It targets 1.19 and is out of date in places. Never copy from it.
- **Search `~/.cache/ck3-vanilla/` instead of `vanilla/`.** It has the same text files, but is far faster. If it's missing, run `python3 tools/cache_vanilla.py` (about a minute). Art and sound files there hold only their first bytes, so open those from `vanilla/`.
- `vanilla/` and `ate/` are large and slow to read. Search specific subfolders, not the whole tree. They may be missing on a fresh clone; see the setup steps in [README.md](README.md).

## Checking your work

Run `python3 tools/check.py` after every change to `mod/`.

- Exit code 0: everything passed.
- Exit code 1: problems found.
- Exit code 2: some checks could not run. Do not report this as a pass.

After changing a script in `tools/`, run `python3 -m unittest discover tests/tools`.

ck3-tiger can be wrong. If it disagrees with vanilla's files, trust vanilla. The game's own logs have the final word.

To try a change in the game, use the bridge: `python3 tools/ck3.py status`. `python3 tools/try_mod.py` then does a full first load. For the rest, see [bridge/README.md](bridge/README.md). It works only while the owner has it open on Windows. If it is off, say plainly that the change has not been tested in the game.

## Rules

- Make every change on a branch. When the checks pass, merge it into `main` and push. No pull request is needed.
- Never commit anything from `vanilla/` or `ate/`.
- Never try to get around the bridge's limits. If a task needs something it does not allow, ask the owner.
- Copy a vanilla file into `mod/` only when it must be edited to override it.
- A feature is finished only when it has an example, a passing test and a doc page. Update the table in [docs/README.md](docs/README.md) when that happens.
- Don't add features outside the scope in the plan without asking.
- If git reports "dubious ownership", use `git -c safe.directory='*' ...`.
