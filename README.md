# CK3 Total Conversion Template

A starting point for total conversion mods for Crusader Kings III, for modders who have already made a small mod and for the AI agents working with them. It is the smallest case we found that loads and runs with vanilla's content removed, with one plain example of each feature. Everything beyond that is up to you.

**Status: it works.** The game loads our small continent, you can play a ruler, and the tests pass. It has run unattended for over 200 years. The error log still fills up while loading, mostly because vanilla's art files look for things we removed. See [the feature list](docs/README.md) and the [plan](PLAN.md).

Targets CK3 1.21.2, with the DLC that adds game systems.

## Where things are

| Path | What it holds |
|---|---|
| [mod/](mod/) | The mod itself. Only this folder is loaded by the game. |
| [docs/](docs/README.md) | The guide: conventions, and one page per feature |
| [tools/](tools/) | Scripts for checking the mod and running the game |
| [bridge/](bridge/README.md) | The Windows helper that lets agents run CK3 |
| [tests/bridge/](tests/bridge/) | Tests that run in the game through the bridge |
| [PLAN.md](PLAN.md) | Goal, scope, decisions and phases |
| [CLAUDE.md](CLAUDE.md) | Instructions for AI agents |
| `vanilla/` | Your own copy of the game files. Not in git. |

## Setup

1. Open the repo in its dev container.
2. Copy the `game`, `clausewitz` and `jomini` folders from your CK3 install into `vanilla/`, so that `vanilla/game/common` exists. On Steam, the install folder is usually `steamapps/common/Crusader Kings III`.
3. Run `tools/install_tiger.sh` to build [ck3-tiger](https://github.com/amtep/tiger), a script checker. This takes a few minutes.
4. Run `python3 tools/cache_vanilla.py`. It copies the game's text files into the container, which makes checks and searches about ten times faster. Run it again whenever you replace `vanilla/`.
5. Run `python3 tools/check.py`.
6. To let agents run the game, install the [bridge](bridge/README.md).

## Licence

Our own work is under the [MIT licence](LICENSE). Crusader Kings III and its files belong to Paradox Interactive and are not covered by it.
