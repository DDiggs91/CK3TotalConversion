#!/usr/bin/env python3
"""Write copies of vanilla's art scripts without the parts that name missing things.

  trim_vanilla.py          write the files listed in tools/vanilla-trim.txt
  trim_vanilla.py --check  only say whether they are up to date

Vanilla picks clothes, backgrounds and animations with rules such as "if the
religion is Christianity, use this picture". Without vanilla's religions, each
rule logs an error and never applies. This tool works out which rules can never
apply, because they name something that is neither in mod/ nor in the vanilla
folders we keep, and leaves them out. The art the game picks stays the same.

A trimmed file keeps vanilla's name, so the game reads it in place of vanilla's.
Run this again after a game update, and after adding or removing content that
the art should react to. Don't edit the results by hand.

Exit codes: 0 = done or up to date, 1 = out of date, 2 = could not run.
"""

import argparse
import re
import sys
from pathlib import Path

import cache_vanilla
import clear_vanilla

REPO = Path(__file__).resolve().parent.parent
MOD = REPO / "mod"
LIST = Path(__file__).resolve().with_name("vanilla-trim.txt")
HEADER = "# Overrides vanilla: leaves out rules about content we dropped. Made by tools/trim_vanilla.py.\n"

TOKEN = re.compile(r'#[^\n]*|"[^"\n]*"|@\[[^\]\n]*\]|[<>!?=]=|[{}=<>]|[^\s{}=<>!?#"]+|[!?]')
OPERATORS = {"=", "<", ">", "<=", ">=", "!=", "?=", "=="}

# Blocks whose contents are a yes-or-no question.
TRIGGERS = {"trigger", "limit", "is_valid_custom", "is_valid", "is_shown"}
# Settings that sit beside the question inside a weight's "modifier" block.
WEIGHT_SETTINGS = {"add", "factor", "multiply", "desc", "min", "max"}
# "prefix:name" links to a database entry, which may be gone.
LINKS = {"religion", "faith", "culture", "title", "character", "dynasty", "house", "trait", "doctrine",
         "government_type", "struggle", "situation", "geographical_region", "activity_type", "cultural_pillar", "trade_good_type", "rite"}
# Defined inside other things, so any mention in the mod counts.
NESTED = {"faith", "rite", "house", "cultural_pillar"}
# These name a word that other files hand out, not an entry with a definition.
WORDS = {"government_has_flag", "has_building_gfx", "has_clothing_gfx", "has_coa_gfx", "has_unit_gfx",
         "has_doctrine_parameter", "rite_has_parameter", "has_cultural_parameter", "has_personal_tenet_flag",
         "has_house_aspiration_parameter", "has_building_with_flag", "has_dynasty_perk", "geographical_region",
         "has_trait", "has_current_phase"}
# Outside questions, a name only matters in these lists. Elsewhere it is art.
NAME_LISTS = {"traits"}
# An entry must keep at least one of each of these that it had.
REQUIRED = {"background", "icon", "header_background"}
# Vanilla also uses these plain words as names.
ENGINE_WORDS = {"yes", "no", "none", "default", "all"}
YES, NO = object(), object()


class Node:
    """One statement: key, operator and value. A bare word has only a value."""

    def __init__(self, key, op, value, tag=None):
        self.key, self.op, self.value, self.tag = key, op, value, tag

    def block(self):
        return self.value if isinstance(self.value, list) else None

    def copy(self, **changes):
        node = Node(self.key, self.op, self.value, self.tag)
        node.__dict__.update(changes)
        return node


def parse(text: str) -> list[Node]:
    tokens = [t for t in TOKEN.findall(text.lstrip("\ufeff")) if not t.startswith("#")]
    position = 0

    def value():
        nonlocal position
        token = tokens[position]
        position += 1
        if token == "{":
            return items(True), None
        # Colours and lists look like: rgb { 1 2 3 }
        if token in ("rgb", "hsv", "hsv360", "hex") and position < len(tokens) and tokens[position] == "{":
            position += 1
            return items(True), token
        return token, None

    def items(inside):
        nonlocal position
        found = []
        while position < len(tokens):
            if tokens[position] == "}":
                if not inside:
                    raise ValueError("a } too many")
                position += 1
                return found
            if tokens[position] in OPERATORS:
                raise ValueError(f"unexpected {tokens[position]}")
            if tokens[position] != "{" and position + 1 < len(tokens) and tokens[position + 1] in OPERATORS:
                key, op = tokens[position], tokens[position + 1]
                position += 2
                found.append(Node(key, op, *value()))
            else:
                found.append(Node(None, None, *value()))
        if inside:
            raise ValueError("a } is missing")
        return found

    return items(False)


def write(nodes: list[Node], depth: int = 0) -> str:
    out = []
    for node in nodes:
        start = "\t" * depth + (f"{node.key} {node.op} " if node.key else "") + (f"{node.tag} " if node.tag else "")
        block = node.block()
        if block is None:
            out.append(f"{start}{node.value}\n")
        elif all(n.key is None and n.block() is None for n in block):
            out.append(f"{start}{{ {' '.join(n.value for n in block)} }}\n" if block else f"{start}{{}}\n")
        else:
            out.append(f"{start}{{\n{write(block, depth + 1)}" + "\t" * depth + "}\n")
    return "".join(out)


class Known:
    """What exists in the mod, and what exists only in vanilla's dropped folders."""

    def __init__(self, game: Path, dropped: list[str], mod: Path, extra: set[str]):
        self.words = set()
        here = set()
        for path in mod.rglob("*.txt"):
            # Our trimmed copies still name vanilla things, so they prove nothing.
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            if text.startswith(HEADER) or "tests" in path.parts:
                continue
            words = set(re.findall(r"[\w\-]+", re.sub(r"#[^\n]*", "", text)))
            self.words |= words
            # Art is often named after what it belongs to, which may be gone.
            if not {"coat_of_arms", "gfx"} & set(path.parts):
                here |= defined(text)
        theirs = set()
        for name in dropped:
            if name.startswith("common/"):
                for path in (game / name).glob("*.txt"):
                    theirs |= defined(path.read_text(encoding="utf-8-sig", errors="replace"))
        self.here = here
        self.gone = {w for w in theirs | extra if not re.fullmatch(r"[\d.]+", w)} - here - ENGINE_WORDS

    def is_gone(self, word: str, key: str | None = None) -> bool:
        word = word.strip('"')
        if word in self.gone:
            return True
        if key in WORDS:
            return word not in self.words
        for part in word.split("."):
            prefix, colon, name = part.partition(":")
            if colon and prefix in LINKS and name not in (self.words if prefix in NESTED else self.here):
                return True
            if colon and prefix == "scope" and f"scope:{name}" in self.gone:
                return True
        return False


def defined(text: str) -> set[str]:
    """Names a file defines: outermost ones, plus titles and faiths, which sit inside others."""
    text = re.sub(r'#[^\n]*|"[^"\n]*"', "", text)
    found, depth = set(), 0
    for match in re.finditer(r"([\w\-.]+)\s*=\s*(\{)?|[{}]", text):
        if match.group() == "}":
            depth -= 1
        elif match.group() == "{":
            depth += 1
        else:
            name = match.group(1)
            if depth == 0 or re.match(r"[ekdcbh]_\w", name):
                found.add(name)
            depth += bool(match.group(2))
    return found


class Trimmer:
    def __init__(self, known: Known):
        self.known = known

    # --- questions ---

    def ask(self, nodes: list[Node], mode: str = "AND"):
        """Simplify a list of conditions. Returns YES, NO or the conditions that are left."""
        left = []
        nodes = self.chain(nodes, "trigger_if", "trigger_else_if", "trigger_else")
        for node in nodes:
            answer = self.condition(node)
            if answer is (NO if mode == "AND" else YES):
                return answer
            if answer not in (YES, NO):
                left.append(answer)
        if not left:
            return YES if mode == "AND" else NO
        return left

    def condition(self, node: Node):
        key, block = node.key, node.block()
        if key is None:
            return NO if block is None and self.known.is_gone(node.value) else node
        if key in ("AND", "OR", "NOT", "NOR", "NAND") and block is not None:
            if not block:
                return node
            answer = self.ask(block, "AND" if key in ("AND", "NAND") else "OR")
            if key in ("NOT", "NOR", "NAND"):
                if answer in (YES, NO):
                    return NO if answer is YES else YES
            elif answer in (YES, NO):
                return answer
            if key in ("AND", "OR") and len(answer) == 1:
                return answer[0]
            return node.copy(value=answer)
        if self.known.is_gone(key):
            return YES if node.value == "no" else NO
        # Clothing rules take a style. The mod defines one rule for each style it has.
        style = next((n.value for n in block or [] if n.key == "CULTURE_INPUT"), None)
        if style and f"portrait_{style}_clothing_trigger" not in self.known.here:
            return NO
        if block is None:
            if self.known.is_gone(node.value, key):
                return YES if node.op == "!=" else NO
            return node
        if not block:
            return node
        answer = self.ask(block)
        if answer is NO:
            return NO
        # Nothing left to ask, but the thing it asked about must still exist.
        return node.copy(value=[]) if answer is YES else node.copy(value=answer)

    def chain(self, nodes: list[Node], first: str, middle: str, last: str) -> list[Node]:
        """Drop the branches of an if/else that can never be taken."""
        out, open_chain = [], False
        for node in nodes:
            if node.key not in (first, middle, last):
                out.append(node)
                continue
            if node.key == first:
                open_chain = False
            limit = next((n for n in node.block() if n.key == "limit"), None)
            if limit and self.ask(limit.block()) is NO:
                continue
            if node.key == last and not open_chain:
                out.extend(node.block())
                continue
            out.append(node if open_chain or node.key == first else node.copy(key=first))
            open_chain = True
        return out

    # --- everything else ---

    def trim(self, nodes: list[Node]) -> list[Node]:
        out = []
        for node in self.chain(nodes, "if", "else_if", "else"):
            if node.key in NAME_LISTS and node.block() is not None:
                names = [n for n in node.block() if not self.known.is_gone(n.value)]
                if names:
                    out.append(node.copy(value=names))
            elif node.block() is None:
                out.append(node)
            else:
                kept = self.trim_block(node)
                if kept is not None:
                    out.append(kept)
        return out

    def trim_block(self, node: Node) -> Node | None:
        """Trim one block. None means it can never be used."""
        block = []
        for child in node.block():
            inside = child.block()
            if child.key in TRIGGERS and inside is not None:
                answer = self.ask(inside)
                if answer is NO:
                    return None
                if answer is not YES:
                    block.append(child.copy(value=answer))
                elif not inside:
                    block.append(child)
                elif child.key == "limit":
                    # An "if" must have a limit.
                    block.append(child.copy(value=[Node("always", "=", "yes")]))
            elif child.key in ("weight", "ai_will_do") and inside is not None:
                block.append(child.copy(value=self.weight(inside)))
            else:
                block.append(child)
        done = [n for n in block if n.key in TRIGGERS or n.key in ("weight", "ai_will_do")]
        rest = self.trim([n for n in block if n not in done])
        for key in sorted(REQUIRED - {n.key for n in rest}):
            last = next((n for n in reversed(block) if n.key == key and n.block()), None)
            if last:
                rest.append(last.copy(value=[n for n in last.block() if n.key != "trigger"]))
        # Keep the order, because the game takes the first rule that fits.
        order = {id(n): i for i, n in enumerate(done)}
        result = [n for n in block if id(n) in order]
        result = [n for n in result if n.key != "weight"] + rest + [n for n in result if n.key == "weight"]
        # A trait's look with no trait left to show.
        if any(n.key in NAME_LISTS for n in block) and not any(n.key in NAME_LISTS for n in rest):
            return None
        # An animation variant that nothing can choose any more.
        keys = {n.key for n in result}
        if {"animation", "weight"} <= keys and self.is_zero(next(n for n in result if n.key == "weight")):
            return None
        return node.copy(value=result)

    def is_zero(self, weight: Node) -> bool:
        block = weight.block()
        return block is not None and all(n.key == "base" and n.value == "0" for n in block)

    def weight(self, nodes: list[Node]) -> list[Node]:
        out = []
        for node in nodes:
            block = node.block()
            if node.key and self.known.is_gone(node.key):
                continue
            if block is None:
                if not self.known.is_gone(node.value):
                    out.append(node)
                continue
            if node.key != "modifier":
                kept = self.trim_block(node)
                if kept is not None:
                    out.append(kept)
                continue
            settings = [n for n in block if n.key in WEIGHT_SETTINGS]
            if any(n.block() is None and self.known.is_gone(n.value) for n in settings):
                continue
            answer = self.ask([n for n in block if n not in settings])
            if answer is NO:
                continue
            out.append(node.copy(value=self.trim(settings) + ([] if answer is YES else answer)))
        return out


def read_list(path: Path = LIST) -> tuple[list[str], set[str]]:
    files, never = [], set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if line.startswith("never "):
            never.add(line[6:].strip())
        elif line:
            files.append(line)
    return files, never


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="change nothing")
    options = parser.parse_args()
    source = REPO / "vanilla/game"
    if not cache_vanilla.cache_is_current() or not source.is_dir():
        print("Needs vanilla/ and its text cache. Run tools/cache_vanilla.py first.", file=sys.stderr)
        return 2
    game = cache_vanilla.CACHE / "game"
    files, never = read_list()
    known = Known(game, clear_vanilla.folders_to_drop(game, clear_vanilla.read_keep()), MOD, never)
    trimmer = Trimmer(known)
    stale = []
    before = after = 0
    for name in files:
        # The cache cuts off files it takes for art, such as .modifierpack.
        path = game / name if name.endswith(".txt") else source / name
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        try:
            result = "\ufeff" + HEADER + write(trimmer.trim(parse(text)))
        except ValueError as problem:
            print(f"{name}: {problem}", file=sys.stderr)
            return 2
        before, after = before + len(text), after + len(result)
        target = MOD / name
        if not target.is_file() or target.read_text(encoding="utf-8") != result:
            stale.append(name)
            if not options.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(result, encoding="utf-8", newline="\n")
    if options.check:
        print("\n".join(["Out of date: run tools/trim_vanilla.py", *stale]) if stale else "Trimmed files are up to date")
        return 1 if stale else 0
    print(f"{len(files)} files, {len(stale)} changed: {before // 1000} KB of vanilla became {after // 1000} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
