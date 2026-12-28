import unittest
from pathlib import Path

from scenarios import load_scenario

BASE = Path(__file__).resolve().parents[1]


class PackagedScenariosTests(unittest.TestCase):
    def test_two_reproducible_scenarios_are_packaged(self):
        self.assertTrue((BASE / "scenarios" / "scenario_1.json").is_file())
        self.assertTrue((BASE / "scenarios" / "scenario_2.json").is_file())

    def test_scenario_one_contains_four_synthetic_files(self):
        data = load_scenario(BASE / "scenarios" / "scenario_1.json")
        self.assertEqual(len(data["files"]), 4)
        self.assertEqual(data["files"][0]["name"], "archive_opale_613.txt")

    def test_scenario_two_has_one_missing_profile_category(self):
        data = load_scenario(BASE / "scenarios" / "scenario_2.json")
        self.assertNotIn("historique", data["browser_profile"])

    def test_no_physical_demo_files_or_import_sandbox_module(self):
        self.assertFalse((BASE / "fichiers_physiques_demo").exists())
        self.assertFalse((BASE / "user_file_sandbox.py").exists())

    def test_calculator_has_no_file_import_ui(self):
        source = (BASE / "calculator_app.py").read_text(encoding="utf-8")
        self.assertNotIn("filedialog", source)
        self.assertNotIn("import_file", source)
        self.assertNotIn("Importer une copie", source)


if __name__ == "__main__":
    unittest.main()
