# Agent guide

This repo is a template for total conversion mods for Crusader Kings III. Its readers are modders and their agents, so clear examples matter more than clever ones.

**Read first:** [PLAN.md](PLAN.md) for scope, decisions and the current phase, then [docs/conventions.md](docs/conventions.md).

**Current phase:** Phase 1 (foundations) is done. Next is Phase 2 (the bridge).

## Looking things up

- **`vanilla/game/` is the authority on syntax.** CK3 changes often, so look things up here instead of relying on memory or the web.
- Most vanilla folders contain a `_<name>.info` file documenting every field. Read it before writing that kind of content.
- `vanilla/game/_commandline_options.info` lists the launch options. `vanilla/game/tests/_tests.info` documents scripted tests.
- `ate/` is the After the End mod. Use it only to see how a large conversion is organised. It targets 1.19 and is out of date in places. Never copy from it.
- Both folders are large. Search specific subfolders, not the whole tree. They may be missing on a fresh clone; see the setup steps in [README.md](README.md).

## Checking your work

Run `python3 tools/check.py` after every change to `mod/`.

- Exit code 0: everything passed.
- Exit code 1: problems found.
- Exit code 2: some checks could not run. Do not report this as a pass.

ck3-tiger can be wrong. If it disagrees with vanilla's files, trust vanilla. The game's own logs have the final word.

You cannot run CK3 from this container. Until the bridge exists, say plainly that a change has not been tested in the game.

## Rules

- Never commit anything from `vanilla/` or `ate/`.
- Copy a vanilla file into `mod/` only when it must be edited to override it.
- A feature is finished only when it has an example, a passing test and a doc page. Update the table in [docs/README.md](docs/README.md) when that happens.
- Don't add features outside the scope in the plan without asking.
- If git reports "dubious ownership", use `git -c safe.directory='*' ...`.
