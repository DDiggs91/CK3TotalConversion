"""Tests for tools/rename_mod.py. Run: python3 -m unittest discover tests/tools"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import rename_mod

# Built in parts, so that renaming the template does not change this test.
OLD = "t" + "ct"


class RenameTest(unittest.TestCase):
    def test_ids_are_renamed_wherever_the_prefix_stands(self):
        text = f"{OLD}_brave k_{OLD}_north {OLD}0001 `{OLD}`"
        self.assertEqual(rename_mod.rename_text(text.encode(), "abc"), b"abc_brave k_abc_north abc0001 `abc`")

    def test_other_words_and_the_bridge_file_stay(self):
        self.assertIsNone(rename_mod.rename_text(f"{OLD}ics xy{OLD}_a mod/{OLD}_template.mod".encode(), "abc"))

    def test_a_byte_order_mark_and_line_endings_are_kept(self):
        data = b"\xef\xbb\xbf" + f"{OLD}_a = {{}}\r\n".encode()
        self.assertEqual(rename_mod.rename_text(data, "abc"), b"\xef\xbb\xbfabc_a = {}\r\n")

    def test_files_that_are_not_text_are_left_alone(self):
        self.assertIsNone(rename_mod.rename_text(b"\xff\xfe" + OLD.encode() + b"_a", "abc"))
        self.assertIsNone(rename_mod.rename_text(b"\0" + OLD.encode() + b"_a", "abc"))

    def test_of_the_bridge_only_the_readme_is_changed(self):
        repo = Path(__file__).resolve().parents[2]
        bridge = [p for p in rename_mod.files_to_change(repo) if p.is_relative_to(repo / "bridge")]
        self.assertEqual(bridge, [repo / "bridge/README.md"])


if __name__ == "__main__":
    unittest.main()
