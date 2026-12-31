#!/usr/bin/env python3
"""Open the game's windows one after another, to find those that crash.

A window can crash because it looks up something that the mod left out, and
nothing shows that until somebody opens it. This writes a short script into
the mod, which opens a window every few days, and removes it afterwards.

It starts the game once. The windows in PAUSING stop the script behind them,
so they are left out, and each needs a run of its own. After a crash, it says
which window did it and how to go on with the rest.

  try_windows.py                      open every window that doesn't pause the game
  try_windows.py title_view my_realm  only those whose name contains one of these
  try_windows.py royal_court          a pausing window, by its full name
  try_windows.py --setup "<effect>"   first run this on the player's ruler
  try_windows.py --title c_tct_frost  play as somebody else

Exit codes: 0 = every window opened, 1 = one crashed or stopped the game, 3 = the bridge is not running.
"""

import argparse
import re
import sys
import time

import ck3
import errors
import try_mod

SCRIPT = ck3.REPO / "mod/common/on_action/zz_tct_windows_trial.txt"
DAYS = 3
STALLED_POLLS = 3  # Some windows, such as the barbershop, pause the game
MARK = "TCT WINDOW"



def in_scope(scope: str, view: str, more: str = "") -> str:
    """The effect that opens a window from another scope. "prev" is the player there."""
    return f"{scope} = {{ open_view_data = {{ view = {view} player = prev {more}}} }}"


# Name -> the effect that opens it. Most windows belong to the player's character.
WINDOWS = {
    name: f"open_view_data = {{ view = {name} player = this }}"
    for name in """activity_list_window activity_log build_queue character character_finder character_focus
    council_window court_window decisions designate_heir diarchy dynasty_tree_view epidemics
    factions_window find_title geographical_regions government_administration hud_ruler_objective
    intrigue_window inventory kill_list knights ledger legends lineage_view
    manage_tax_slots memories message_settings military my_realm organization outliner raid situations
    trade_window travel_planner treasury_budget_change""".split()
}
# The others belong to something else. The game may crash when they are opened from the wrong scope.
WINDOWS |= {
    "faith": in_scope("faith", "faith"),
    "faith foreign": in_scope("title:k_tct_east.holder.faith", "faith"),
    "faith_conversion": in_scope("title:k_tct_east.holder.rite", "faith_conversion"),
    "personal_beliefs_window": in_scope("rite", "personal_beliefs_window", "data = prev "),
    "culture_window": in_scope("culture", "culture_window"),
    "culture_window foreign": in_scope("title:k_tct_east.holder.culture", "culture_window"),
    "add_culture_tradition": in_scope("culture", "add_culture_tradition"),
    "dynasty_house_view": in_scope("house", "dynasty_house_view"),
    "dynasty_house_view foreign": in_scope("title:k_tct_east.holder.house", "dynasty_house_view"),
    "character foreign": in_scope("title:k_tct_east.holder", "character"),
    "holding_view": in_scope("capital_province", "holding_view"),
    "holding_view foreign": in_scope("title:k_tct_east.holder.capital_province", "holding_view"),
    "domicile": "domicile ?= { open_view_data = { view = domicile player = prev } }",
    "title_election": in_scope("primary_title", "title_election"),
    "title_appointment": in_scope("primary_title", "title_appointment"),
}
for title in ("e_tct_example", "k_tct_north", "k_tct_east", "d_tct_highlands", "c_tct_pine", "b_tct_pine_1"):
    WINDOWS[f"title_view_window {title}"] = in_scope(f"title:{title}", "title_view_window")
for path in sorted((ck3.REPO / "mod/common").glob("*/tct_*.txt")) + sorted((ck3.REPO / "mod/common/activities/activity_types").glob("*.txt")):
    # Our own decisions and activities each fill a window of their own.
    view = {"decisions": "decision_detail", "activity_types": "activity_list_detail_host_window"}.get(path.parent.name)
    if view:
        kind = "decision" if view == "decision_detail" else "activity_type"
        for name in re.findall(r"^(tct_\w+) = \{", path.read_text(encoding="utf-8-sig"), re.MULTILINE):
            WINDOWS[f"{view} {name}"] = f"open_view_data = {{ view = {view} data = {kind}:{name} player = this }}"
# The script can't go on behind these: they pause the game, and after the player's death
# nothing is left to open windows for the old ruler.
PAUSING = {name: f"open_view_data = {{ view = {name} player = this }}" for name in ("lifestyle", "royal_court", "barbershop")}
PAUSING["dynasty_legacy_window"] = in_scope("dynasty", "dynasty_legacy_window")
PAUSING["player_death"] = "death = natural"


def script(windows: dict[str, str], setup: str) -> str:
    start = [f"\t\t\ttrigger_event = {{ on_action = tct_window_{i} days = {DAYS * (i + 1)} }}" for i in range(len(windows) + 1)]
    parts = [
        "on_game_start_after_lobby = { on_actions = { tct_windows_trial } }",
        "tct_windows_trial = {\n\teffect = {\n\t\tevery_player = {\n\t\t\t" + setup + "\n" + "\n".join(start) + "\n\t\t}\n\t}\n}",
    ]
    for i, (name, effect) in enumerate(windows.items()):
        parts.append(f'tct_window_{i} = {{\n\teffect = {{\n\t\tdebug_log = "{MARK} {name}"\n\t\t{effect}\n\t}}\n}}')
    parts.append(f'tct_window_{len(windows)} = {{\n\teffect = {{\n\t\tdebug_log = "{MARK} END"\n\t}}\n}}')
    return "\ufeff" + "\n\n".join(parts) + "\n"


def opened() -> list[str]:
    """The windows named in the newest debug log, in order."""
    try_mod.ask("logs")
    log = errors.newest_log()
    text = (log.parent / "debug.log").read_text(encoding="utf-8", errors="replace") if log else ""
    return re.findall(rf"{MARK} ([\w ]+?)\s*$", text, re.MULTILINE)


def try_windows(windows: dict[str, str], setup: str, title: str, minutes: float) -> tuple[list[str], bool]:
    """The windows that opened, in order, and whether the game was still running at the end."""
    SCRIPT.write_text(script(windows, setup), encoding="utf-8")
    try:
        try_mod.ask("launch", {"mode": "play", "mod": True, "max_minutes": 30, "title": title})
        time.sleep(35)
        try:
            try_mod.ask("test", {"name": "windows"}, timeout=300)
        except try_mod.StepFailed as problem:
            print(problem)
        end = time.monotonic() + minutes * 60
        seen, stalled = [], 0
        while time.monotonic() < end and stalled < STALLED_POLLS and try_mod.is_running():
            time.sleep(4)
            before, seen = seen, opened()
            stalled = stalled + 1 if seen == before else 0
            if "END" in seen:
                break
        alive = try_mod.is_running()
        if alive:
            try_mod.ask("screenshot")
        seen = opened()
        try_mod.close_game()
        return seen, alive
    finally:
        SCRIPT.unlink()


def choose(only: list[str]) -> dict[str, str]:
    """The windows to open in one start of the game."""
    pausing = [name for name in only if name in PAUSING]
    if pausing:
        return {pausing[0]: PAUSING[pausing[0]]}
    return {n: e for n, e in WINDOWS.items() if not only or any(word in n for word in only)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("only", nargs="*", help="open only windows whose name contains one of these")
    parser.add_argument("--start", default="", help="skip the windows before this one")
    parser.add_argument("--setup", default="", help="an effect to run first on the player's ruler")
    parser.add_argument("--title", default="k_tct_north", help="whose ruler to play (default k_tct_north)")
    parser.add_argument("--minutes", type=float, default=2, help="how long to wait after loading (default 2)")
    options = parser.parse_args()
    if ck3.live_status() is None:
        print(ck3.NOT_RUNNING, file=sys.stderr)
        return 3
    if try_mod.is_running():
        print("A game is already running. Close it with: python3 tools/ck3.py stop", file=sys.stderr)
        return 1
    windows = choose(options.only)
    if not windows:
        parser.error("no window has such a name")
    if options.start:
        names = list(windows)
        if options.start not in names:
            parser.error(f"no window is called {options.start!r}")
        windows = {n: windows[n] for n in names[names.index(options.start):]}
    seen, alive = try_windows(windows, options.setup, options.title, options.minutes)
    names = list(windows)
    last = seen[-1] if seen else None
    if last == "END" or (alive and last == names[-1] and last in PAUSING):
        print(f"Opened all {len(windows)} windows. None crashed the game.")
        return 0
    if last is None:
        print("The game closed or stopped before the first window.")
        return 1
    print(f"{last} {'stopped the script, or time ran out' if alive else 'crashed the game'}, after {len(seen) - 1} good windows.")
    behind = names[names.index(last) + 1:]
    if behind:
        print(f'To go on with the {len(behind)} windows behind it, add: --start "{behind[0]}"')
    return 1


if __name__ == "__main__":
    sys.exit(main())
