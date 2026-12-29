"""Tests for tools/check_content.py. Run: python3 -m unittest discover tests/tools"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from check_content import check_content


class ContentTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.mod = Path(folder.name)

    def add(self, name: str, text: str) -> None:
        path = self.mod / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8-sig")

    def assert_one_problem(self, *parts: str) -> None:
        problems = check_content(self.mod)
        self.assertEqual(len(problems), 1, problems)
        for part in parts:
            self.assertIn(part, problems[0])

    def test_an_empty_mod_has_no_problems(self):
        self.assertEqual(check_content(self.mod), [])

    def test_a_building_that_no_district_lists_is_reported(self):
        self.add("common/buildings/a.txt", "mill = { cost = { gold = 1 } }")
        self.add("common/districts/a.txt", "farm = { buildings = { barn } } # mill")
        self.assert_one_problem("common/buildings/a.txt", "mill")

    def test_main_buildings_and_higher_levels_count_as_listed(self):
        self.add("common/buildings/sub/a.txt", "hall = {}\nmill_1 = { next_building = mill_2 }\n"
                 "mill_2 = { next_building = mill_3 }\nmill_3 = {}")
        self.add("common/districts/a.txt", "farm = { primary_building = hall buildings = { mill_1 } }")
        self.assertEqual(check_content(self.mod), [])

    def test_scenery_and_great_projects_need_no_district(self):
        self.add("common/buildings/a.txt", "wall = { is_graphical_background = yes }\ntomb = { great_project_type = x }")
        self.assertEqual(check_content(self.mod), [])

    def test_only_joining_the_first_era_is_reported(self):
        self.add("common/culture/eras/a.txt", "late = { year = 900 }\nearly = { year = 0 }")
        self.add("history/cultures/north.txt", "800.1.1 = { join_era = late }")
        self.assertEqual(check_content(self.mod), [])
        self.add("history/cultures/south.txt", "800.1.1 = { join_era = early }")
        self.assert_one_problem("history/cultures/south.txt", "early")

    def test_a_government_missing_from_the_define_is_reported(self):
        self.add("common/governments/a.txt", "crown = {}\ntribe = {}")
        self.assertEqual(check_content(self.mod), [])  # Vanilla's list applies, and we don't read it
        self.add("common/defines/a.txt", 'NGovernment = { GOVERNMENT_TYPES = { "crown" } }')
        self.assert_one_problem("common/governments/a.txt", "tribe")

    def test_a_plain_number_that_a_window_explains_is_reported(self):
        self.add("common/script_values/a.txt", "other = 0\ndebate_outcome_value = { value = 0 }")
        self.assertEqual(check_content(self.mod), [])
        self.add("common/script_values/b.txt", "appointment_title_value = 0")
        self.assert_one_problem("common/script_values/b.txt", "appointment_title_value = { value = 0 }")

    def test_a_broken_file_is_reported(self):
        self.add("common/buildings/a.txt", "mill = {")
        self.assert_one_problem("common/buildings/a.txt", "brace")


if __name__ == "__main__":
    unittest.main()
