"""Find content that the game would ignore or report, and that ck3-tiger does not notice.

Used by check.py. Reads only the mod, so it also runs without the game's files.
"""

from pathlib import Path

from trim_vanilla import Node, parse


# The game's windows show how these are worked out, by calling GetScriptValueBreakdown.
# The game crashes when one of them is a plain number.
SHOWN_VALUES = {
    "appointment_investment_cap",
    "appointment_title_value",
    "character_difficulty_value",
    "child_examination_success_chance_value",
    "debate_outcome_value",
    "destiny_score_interest",
    "disciples_limit_value",
    "hunt_success_chance_value",
    "inspection_success_chance_value",
    "pam_papal_pious_priority_value",
    "pam_papal_populist_priority_value",
    "pam_papal_powerful_priority_value",
    "situation_ghibelline_group_score",
    "situation_guelph_ghibelline_score_total",
    "situation_guelph_group_score",
}


def children(node: Node, key: str) -> list[Node]:
    return [n for n in node.block() or [] if n.key == key]


def words(node: Node, key: str) -> list[str]:
    """The words in `key = word` and `key = { word word }`."""
    found = []
    for child in children(node, key):
        block = child.block()
        found += [child.value] if block is None else [n.value for n in block if n.key is None and n.block() is None]
    return found


class Content:
    def __init__(self, mod: Path):
        self.mod = mod
        self.problems: list[str] = []

    def load(self, folder: str, plain: bool = False) -> list[tuple[str, Node]]:
        """Every `name = { ... }` in a folder, in the order the game reads them. Or every `name = word`, if plain."""
        found = []
        for path in sorted((self.mod / folder).rglob("*.txt")):
            rel = path.relative_to(self.mod).as_posix()
            try:
                nodes = parse(path.read_text(encoding="utf-8-sig", errors="replace"))
            except (ValueError, IndexError):
                self.problems.append(f"{rel}: could not be read. Look for a missing or extra brace.")
                continue
            found += [(rel, node) for node in nodes if node.key and (node.block() is None) == plain]
        return found

    def check_buildings(self) -> None:
        """A building must be in a district, or be a higher level of one that is."""
        buildings = self.load("common/buildings")
        higher = {node.key: words(node, "next_building") for _, node in buildings}
        waiting = []
        for _, district in self.load("common/districts"):
            waiting += words(district, "primary_building") + words(district, "buildings")
        reached = set()
        while waiting:
            name = waiting.pop()
            if name not in reached:
                reached.add(name)
                waiting += higher.get(name, [])
        for rel, node in buildings:
            # Vanilla has a few buildings that are only scenery, or that a great project builds.
            special = "yes" in words(node, "is_graphical_background") or children(node, "great_project_type")
            if node.key not in reached and not special:
                self.problems.append(
                    f"{rel}: nobody can build {node.key}. List it in a district in common/districts/, "
                    "or in next_building of the level below it"
                )

    def check_eras(self) -> None:
        """Every culture starts in the first era, and the game reports an error if it joins it again."""
        years = {}
        for _, era in self.load("common/culture/eras"):
            for year in words(era, "year"):
                if year.isdigit():
                    years[era.key] = int(year)
        first = min(years, key=years.get, default=None)
        for rel, date in self.load("history/cultures"):
            if first and first in words(date, "join_era"):
                self.problems.append(f"{rel}: remove join_era = {first}. Every culture starts in the first era")

    def check_governments(self) -> None:
        """The game reports an error for each government missing from its own list."""
        listed = None
        for _, group in self.load("common/defines"):
            if group.key == "NGovernment" and children(group, "GOVERNMENT_TYPES"):
                # The last list read replaces the earlier ones.
                listed = {name.strip('"') for name in words(group, "GOVERNMENT_TYPES")}
        if listed is None:
            return  # The mod uses vanilla's list
        for rel, node in self.load("common/governments"):
            if node.key not in listed:
                self.problems.append(f"{rel}: add {node.key} to GOVERNMENT_TYPES in common/defines/")

    def check_shown_values(self) -> None:
        """A window that shows the parts of a plain number crashes the game."""
        for rel, node in self.load("common/script_values", plain=True):
            if node.key in SHOWN_VALUES:
                self.problems.append(
                    f"{rel}: write {node.key} = {{ value = {node.value} }}. The game crashes when a window shows a plain number"
                )


def check_content(mod: Path) -> list[str]:
    content = Content(mod)
    content.check_buildings()
    content.check_eras()
    content.check_governments()
    content.check_shown_values()
    return content.problems
