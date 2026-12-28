"""Rewrite the game's scripted tests as scripted effects, which ck3-tiger can check.

ck3-tiger does not read the tests/ folder, so mistakes there would go unnoticed.
Every line keeps its number, so a report points at the right place in the test.
Used by check.py.
"""

import re

TOKEN = re.compile(r'#[^\n]*|"[^"\n]*"|[{}=]|\s+|[^\s{}="#]+')
# Settings of a test that the game reads. Any other name is a mistake.
SETTINGS = {"name", "character_target", "title_target"}
SCOPES = {"character_target": "character", "title_target": "title"}
# The parts of a test, and the script that has the same meaning in an effect.
PARTS = {
    "assert": ("if = { limit = {", "} }"),
    "expect": ("if = { limit = {", "} }"),
    "effect": ("hidden_effect = {", "}"),
    "target": ("", ""),
}


def as_scripted_effects(text: str) -> str:
    """Turn `test = { character_target = x assert = {...} }` into an effect that runs in x."""
    out: list[str] = []
    closing: list[str] = []  # What to write at the end of each open block
    words: list[str] = []  # A setting inside a test but outside its effects and triggers
    part = flag = ""
    for token in TOKEN.findall(text.removeprefix("\ufeff")):
        depth = len(closing)
        in_script = depth >= 2 and part != "target"
        if token.isspace():
            out.append(token)
        elif token.startswith("#"):
            pass
        elif token == "{":
            opening, end = "{", "}"
            if depth == 1:
                part = words[0]
                opening, end = PARTS.get(part, ("{", "}"))
                words = []
            out.append(opening)
            closing.append(end)
        elif token == "}":
            out.append(closing.pop() if closing else "}")
        elif depth == 0 or in_script:
            out.append(token)
        else:
            words.append(token)
            if len(words) == 3:
                key, _, value = words
                words = []
                if key == "flag":
                    flag = value
                elif key in SCOPES and part == "target" and depth == 2:
                    out.append(f"{SCOPES[key]}:{value} = {{ save_scope_as = {flag} }}")
                elif key in SCOPES:
                    out.append(f"{SCOPES[key]}:{value} = {{")
                    closing[0] = "} }"
                elif depth == 1 and key not in SETTINGS:
                    out.append(f"{key} = {value}")  # ck3-tiger then reports it
        if token == "}" and len(closing) < 2:
            part = ""
    return "".join(out)
