import unittest
from pathlib import Path

from logger_system import EventLogger
from registry import FileRegistry
from scenarios import load_scenario
from simulator import IncidentSimulator

BASE = Path(__file__).resolve().parents[1]


class ScenarioFlowTests(unittest.TestCase):
    def setUp(self):
        self.logger = EventLogger()

    def test_scenario_one_complete_profile_and_four_file_restore(self):
        scenario = load_scenario(BASE / "scenarios" / "scenario_1.json")
        profile = scenario["browser_profile"]
        self.assertEqual({key: len(value) for key, value in profile.items()},
                         {"identifiants": 3, "cookies": 4, "historique": 5})
        registry = FileRegistry(scenario["files"])
        simulator = IncidentSimulator(registry, self.logger)
        before = registry.count_states()
        results = simulator.block_available_files()
        after = registry.count_states()
        restored = simulator.restore_blocked_files()
        final = registry.count_states()
        self.assertEqual(before, {"disponible": 4, "bloque": 0})
        self.assertEqual(sum(item["result"] == "SUCCESS" for item in results), 4)
        self.assertEqual(after, {"disponible": 0, "bloque": 4})
        self.assertEqual(restored, 4)
        self.assertEqual(final, {"disponible": 4, "bloque": 0})

    def test_scenario_two_has_absent_history_and_preblocked_f02(self):
        scenario = load_scenario(BASE / "scenarios" / "scenario_2.json")
        profile = scenario["browser_profile"]
        self.assertNotIn("historique", profile)
        self.assertEqual(len(profile["identifiants"]), 2)
        self.assertEqual(len(profile["cookies"]), 3)
        registry = FileRegistry(scenario["files"])
        simulator = IncidentSimulator(registry, self.logger)
        self.assertEqual(registry.count_states(), {"disponible": 2, "bloque": 1})
        results = simulator.block_available_files()
        self.assertEqual([item["result"] for item in results],
                         ["SUCCESS", "ALREADY_BLOQUE", "SUCCESS"])
        self.assertEqual(registry.count_states(), {"disponible": 0, "bloque": 3})
        simulator.restore_blocked_files()
        self.assertEqual([item["state"] for item in registry.files],
                         ["disponible", "bloque", "disponible"])

    def test_official_double_block_example_f01_is_one_distinct_file(self):
        registry = FileRegistry([
            {"id": "F01", "name": "archive_opale_613.txt", "state": "disponible"}
        ])
        first = registry.set_state("F01", "bloque")
        second = registry.set_state("F01", "bloque")
        blocked_after_second = registry.count_states()["bloque"]
        restore = registry.set_state("F01", registry.initial_states["F01"])
        self.assertEqual((first, second, blocked_after_second, restore),
                         ("SUCCESS", "ALREADY_BLOQUE", 1, "SUCCESS"))
        self.assertEqual(registry.count_states(), {"disponible": 1, "bloque": 0})


if __name__ == "__main__":
    unittest.main()
