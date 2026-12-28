"""Tests for tools/find_folder.py. Run: python3 -m unittest discover tests/tools"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ck3
import find_folder
import try_mod

FOLDERS = [f"common/folder_{i:03}" for i in range(300)]


class SearchTest(unittest.TestCase):
    def search(self, needed, max_runs=40):
        tried = []

        def loads(dropped):
            tried.append(dropped)
            return not set(needed) & set(dropped)

        with contextlib.redirect_stdout(io.StringIO()):
            return find_folder.search(FOLDERS, loads, max_runs), len(tried)

    def test_finds_every_position(self):
        for index in (0, 1, 149, 298, 299):
            with self.subTest(index=index):
                found, runs = self.search([FOLDERS[index]])
                self.assertEqual(found, [FOLDERS[index]])
                self.assertLessEqual(runs, 12)

    def test_finds_several(self):
        needed = [FOLDERS[5], FOLDERS[6], FOLDERS[200]]
        self.assertEqual(sorted(self.search(needed)[0]), needed)

    def test_nothing_wrong(self):
        self.assertEqual(self.search([]), ([], 1))

    def test_gives_up(self):
        with self.assertRaises(find_folder.GiveUp):
            self.search([FOLDERS[5]], max_runs=4)
        with self.assertRaises(find_folder.GiveUp), contextlib.redirect_stdout(io.StringIO()):
            find_folder.search(FOLDERS, lambda dropped: False, 40)


class MainTest(unittest.TestCase):
    TEXT = 'name="Test"\nreplace_path="map_data/x"\nreplace_path="common/laws"\nreplace_path="common/traits"\n'

    def run_main(self, run_step):
        with tempfile.TemporaryDirectory() as folder:
            descriptor = Path(folder) / "descriptor.mod"
            descriptor.write_text(self.TEXT, encoding="utf-8")
            output = io.StringIO()
            with (
                mock.patch.object(find_folder, "DESCRIPTOR", descriptor),
                mock.patch.object(ck3, "live_status", return_value={"game": {"state": "closed"}}),
                mock.patch.object(try_mod, "run_step", lambda step, options: run_step(descriptor.read_text())),
                mock.patch.object(sys, "argv", ["find_folder.py"]),
                contextlib.redirect_stdout(output),
            ):
                code = find_folder.main()
            return code, output.getvalue(), descriptor.read_text(encoding="utf-8")

    def test_names_the_folder_and_restores_the_descriptor(self):
        def run_step(text):
            self.assertIn("map_data/x", text)
            if "common/traits" in text:
                raise try_mod.GameFailed("crash")

        code, output, after = self.run_main(run_step)
        self.assertEqual((code, after), (0, self.TEXT))
        self.assertIn("  common/traits\n", output)
        self.assertNotIn("  common/laws\n", output)

    def test_a_bridge_problem_is_not_blamed_on_a_folder(self):
        def run_step(text):
            raise try_mod.StepFailed("the bridge stopped")

        code, output, after = self.run_main(run_step)
        self.assertEqual((code, after), (1, self.TEXT))
        self.assertIn("Could not tell: the bridge stopped", output)


if __name__ == "__main__":
    unittest.main()
