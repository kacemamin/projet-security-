import unittest
from operator_app import OperatorConsoleApp
from logger_system import EventLogger


class DummyVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


class OperatorProfileReadTests(unittest.TestCase):
    def test_missing_category_is_reported_and_only_existing_entries_count(self):
        app = OperatorConsoleApp.__new__(OperatorConsoleApp)
        app._require_permission = lambda: True
        app.profile_configured = True
        app.profile_read_done = False
        app.profile = {
            "identifiants": ["id1", "id2"],
            "cookies": ["cookie1", "cookie2", "cookie3"],
        }
        app.logger = EventLogger()
        app.counter_var = DummyVar()
        app._refresh_views = lambda: None
        app._save_log_silently = lambda: None

        OperatorConsoleApp.simulate_profile_read(app)

        self.assertTrue(app.profile_read_done)
        self.assertIn("TOTAL TRAITÉ: 5", app.counter_var.value)
        self.assertIn("HISTORIQUE: ABSENTE", app.counter_var.value)
        self.assertTrue(any("PROFILE_CATEGORY_ABSENT" in event for event in app.logger.events))
        self.assertTrue(any("PROFILE_READ_COMPLETE" in event for event in app.logger.events))


if __name__ == "__main__":
    unittest.main()
