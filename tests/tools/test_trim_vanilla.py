import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import trim_vanilla  # noqa: E402


class TrimTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.add(root / "game/common/scripted_triggers/a.txt", "gone_trigger = { always = yes }")
        self.add(root / "game/common/traits/a.txt", "gone_trait = {}\nour_trait = {}")
        self.add(root / "mod/common/traits/a.txt", "our_trait = {}")
        self.add(root / "mod/common/scripted_triggers/a.txt", "portrait_western_clothing_trigger = {}")
        known = trim_vanilla.Known(
            root / "game", ["common/scripted_triggers", "common/traits"], root / "mod", {"scope:never_set"}
        )
        self.trimmer = trim_vanilla.Trimmer(known)

    def add(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def trim(self, text):
        return " ".join(trim_vanilla.write(self.trimmer.trim(trim_vanilla.parse(text))).split())

    def check(self, before, after):
        self.assertEqual(self.trim(before), after)

    def test_writes_back_what_it_reads(self):
        text = 'a = { trigger = { age >= 16 } color = rgb { 1 2 3 } x = "a b" # note\n }'
        self.check(text, 'a = { trigger = { age >= 16 } color = rgb { 1 2 3 } x = "a b" }')

    def test_drops_a_rule_that_can_never_apply(self):
        self.check("a = { t = { trigger = { gone_trigger = yes } r = 1 } t = { r = 2 } }", "a = { t = { r = 2 } }")

    def test_or_loses_only_the_missing_part(self):
        self.check("t = { trigger = { OR = { has_trait = gone_trait has_trait = our_trait } } r = 1 }",
                   "t = { trigger = { has_trait = our_trait } r = 1 }")

    def test_not_missing_is_true(self):
        self.check("t = { trigger = { NOT = { has_trait = gone_trait } } r = 1 }", "t = { r = 1 }")
        self.check("t = { trigger = { gone_trigger = no } r = 1 }", "t = { r = 1 }")

    def test_links_and_scopes_to_missing_things(self):
        self.check("t = { trigger = { this = character:1128 } r = 1 }", "")
        self.check("t = { trigger = { exists = scope:never_set } r = 1 }", "")

    def test_weight_loses_the_modifier_but_keeps_the_entry(self):
        self.check("e = { r = 1 weight = { base = 0 modifier = { add = 5 gone_trigger = yes } } }",
                   "e = { r = 1 weight = { base = 0 } }")

    def test_else_if_becomes_if(self):
        self.check("e = { if = { limit = { gone_trigger = yes } a = 1 } else_if = { limit = { age > 1 } a = 2 } }",
                   "e = { if = { limit = { age > 1 } a = 2 } }")

    def test_clothing_style_we_do_not_have(self):
        rule = "t = { trigger = { x_trigger = { CULTURE_INPUT = %s } } r = 1 }"
        self.check(rule % "mena", "")
        self.assertIn("western", self.trim(rule % "western"))

    def test_art_named_like_missing_content_stays(self):
        self.check("a = { animation = gone_trait 100 = b }", "a = { animation = gone_trait 100 = b }")

    def test_keeps_the_last_background_when_none_can_apply(self):
        self.check("a = { background = { trigger = { gone_trigger = yes } r = 1 } }", "a = { background = { r = 1 } }")

    def test_list_of_traits(self):
        self.check("a = { traits = { gone_trait our_trait } x = 1 }", "a = { traits = { our_trait } x = 1 }")
        self.check("a = { b = { traits = { gone_trait } x = 1 } }", "a = {}")


if __name__ == "__main__":
    unittest.main()
