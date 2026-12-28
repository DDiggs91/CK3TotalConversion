"""Tests for tools/errors.py. Run: python3 -m unittest discover tests/tools"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import errors

LOG = r"""[09:59:31][E][virtualfilesystem.cpp:495]: Could not find texture 'gfx/ce_a.dds'
[09:59:32][E][virtualfilesystem.cpp:495]: Could not find texture 'gfx/ce_a.dds'
[09:59:33][E][script.cpp:284]: Script system error!
  Error: unknown effect
  Script location: file: common\decisions\our_file.txt line: 5
[09:59:34][E][data.cpp:10]: Missing trait tct_brave
[09:59:34][E][data.cpp:10]: No holder for k_tct_north
[09:59:35][E][data.cpp:10]: Missing culture norse
"""


class ErrorsTest(unittest.TestCase):
    def setUp(self):
        self.entries = errors.read_entries(LOG)

    def sort(self, known=()):
        return errors.sort_entries(self.entries, {"common/decisions/our_file.txt"}, set(known))

    def test_an_entry_keeps_its_extra_lines(self):
        self.assertEqual(len(self.entries), 6)
        self.assertIn("line: 5", self.entries[2])

    def test_ours_are_found_by_file_and_by_name(self):
        ours = "\n".join(self.sort()["ours"])
        self.assertIn("our_file.txt", ours)
        self.assertIn("tct_brave", ours)
        self.assertIn("k_tct_north", ours)
        self.assertNotIn("ce_a.dds", ours)
        self.assertNotIn("norse", ours)

    def test_known_errors_are_set_aside(self):
        groups = self.sort(["virtualfilesystem.cpp: Could not find texture 'gfx/ce_a.dds'"])
        self.assertEqual(sum(groups["known"].values()), 2)
        self.assertEqual(sum(groups["new"].values()), 1)

    def test_a_known_error_never_hides_ours(self):
        groups = self.sort(["script.cpp: Script system error!", "data.cpp: Missing trait tct_brave"])
        self.assertEqual(sum(groups["ours"].values()), 3)
        self.assertFalse(groups["known"])

    def test_a_log_in_an_unknown_format_is_not_empty(self):
        self.assertEqual(errors.read_entries("\nsomething went wrong\nand more\n"), ["something went wrong\nand more"])


if __name__ == "__main__":
    unittest.main()
