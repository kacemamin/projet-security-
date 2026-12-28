import unittest
from browser_profile import build_fictitious_profile


class FictitiousBrowserProfileTests(unittest.TestCase):
    def test_builds_only_synthetic_entries_and_requested_counts(self):
        profile = build_fictitious_profile(3, 4, 5)
        self.assertEqual({key: len(value) for key, value in profile.items()},
                         {"identifiants": 3, "cookies": 4, "historique": 5})
        rendered = repr(profile)
        self.assertIn("identifiant_fictif_1", rendered)
        self.assertNotIn("password_value", rendered)

    def test_absent_history_is_absent_not_an_empty_present_category(self):
        profile = build_fictitious_profile(2, 3, 0, historique_absent=True)
        self.assertNotIn("historique", profile)

    def test_rejects_invalid_counts(self):
        with self.assertRaises(ValueError):
            build_fictitious_profile(-1, 0, 0)


if __name__ == "__main__":
    unittest.main()
