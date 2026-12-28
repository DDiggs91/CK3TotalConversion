"""Tests for tools/check_scripted_tests.py. Run: python3 -m unittest discover tests/tools"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from check_scripted_tests import as_scripted_effects


class ScriptedTestsTest(unittest.TestCase):
    def convert(self, extra: str) -> str:
        return as_scripted_effects(f"my_test = {{\n\tcharacter_target = me\n{extra}\texpect = {{ is_alive = yes }}\n}}\n")

    def test_the_target_becomes_the_scope(self):
        self.assertIn("character:me = {", self.convert(""))

    def test_known_settings_are_left_out(self):
        self.assertNotIn("name", self.convert('\tname = "My test"\n'))

    def test_unknown_settings_stay_so_that_they_are_reported(self):
        self.assertIn("expect_fail = yes", self.convert("\texpect_fail = yes\n"))

    def test_spaces_around_the_equals_sign_do_not_matter(self):
        self.assertIn("expect_fail = yes", self.convert("\texpect_fail=yes\n"))
        self.assertIn("character:me = {", as_scripted_effects("t={character_target=me expect={age>=3}}"))


if __name__ == "__main__":
    unittest.main()
