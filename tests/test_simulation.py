import unittest

from registry import FileRegistry
from simulator import IncidentSimulator
from logger_system import EventLogger


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.registry = FileRegistry([
            {"id": "F01", "name": "archive_opale_613.txt", "state": "disponible"}
        ])
        self.logger = EventLogger()
        self.simulator = IncidentSimulator(self.registry, self.logger)

    def test_repeated_block_counts_one_distinct_file_and_one_state_change(self):
        first = self.registry.set_state("F01", "bloque")
        second = self.registry.set_state("F01", "bloque")
        self.assertEqual(first, "SUCCESS")
        self.assertEqual(second, "ALREADY_BLOQUE")
        self.assertEqual(self.registry.count_states(), {"disponible": 0, "bloque": 1})

    def test_restore_returns_to_initial_state(self):
        self.registry.set_state("F01", "bloque")
        restored = self.simulator.restore_blocked_files()
        self.assertEqual(restored, 1)
        self.assertEqual(self.registry.get_file("F01")["state"], "disponible")
        self.assertEqual(self.registry.count_states(), {"disponible": 1, "bloque": 0})

    def test_restore_preserves_scenario_initial_states(self):
        registry = FileRegistry([
            {"id": "F01", "name": "note.txt", "state": "disponible"},
            {"id": "F02", "name": "photo.png", "state": "bloque"},
            {"id": "F03", "name": "archive.zip", "state": "disponible"},
        ])
        simulator = IncidentSimulator(registry, EventLogger())
        simulator.block_available_files()
        simulator.restore_blocked_files()
        self.assertEqual([f["state"] for f in registry.files],
                         ["disponible", "bloque", "disponible"])

    def test_state_changes_are_memory_only_and_do_not_touch_same_named_disk_file(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            unrelated_file = Path(temp) / "archive_opale_613.txt"
            unrelated_file.write_text("unchanged user data", encoding="utf-8")
            registry = FileRegistry([
                {"id": "F01", "name": "archive_opale_613.txt", "state": "disponible"}
            ])
            registry.set_state("F01", "bloque")
            self.assertEqual(registry.get_file("F01")["state"], "bloque")
            self.assertEqual(unrelated_file.read_text(encoding="utf-8"), "unchanged user data")
            registry.set_state("F01", "disponible")
            self.assertEqual(unrelated_file.read_text(encoding="utf-8"), "unchanged user data")

    def test_initially_blocked_file_is_only_a_synthetic_state(self):
        registry = FileRegistry([
            {"id": "F02", "name": "photo_demo.png", "state": "bloque"}
        ])
        self.assertEqual(registry.count_states(), {"disponible": 0, "bloque": 1})

    def test_add_file_adds_only_memory_record(self):
        added = self.registry.add_file("F09", "new_demo.txt")
        self.assertEqual(added["id"], "F09")
        self.assertEqual(len(self.registry.files), 2)

    def test_unknown_id(self):
        self.assertEqual(self.registry.set_state("UNKNOWN", "bloque"), "NOT_FOUND")

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            FileRegistry([
                {"id": "F01", "name": "one.txt", "state": "disponible"},
                {"id": "F01", "name": "two.txt", "state": "disponible"},
            ])


if __name__ == "__main__":
    unittest.main()
