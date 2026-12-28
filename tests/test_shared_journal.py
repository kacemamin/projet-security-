import tempfile
import unittest
from pathlib import Path

from logger_system import EventLogger


class SharedJournalTests(unittest.TestCase):
    def test_two_applications_read_and_write_same_journal(self):
        with tempfile.TemporaryDirectory() as temp:
            journal = Path(temp) / "shared_journal.jsonl"
            user1 = EventLogger(journal)
            user1.set_user("utilisateur1")
            user2 = EventLogger(journal)
            user2.set_user("utilisateur2")

            user1.add("CALCULATION", "CALCULATRICE", "EXPRESSION=25×4 RESULT=100")
            user2.refresh()
            self.assertTrue(any("USER=utilisateur1" in event and "CALCULATION" in event
                                for event in user2.events))

            user2.add("BLOCK_SELECTED", "U001", "SUCCESS")
            user1.refresh()
            self.assertTrue(any("USER=utilisateur2" in event and "BLOCK_SELECTED" in event
                                for event in user1.events))
            self.assertEqual(len(user1.events), 2)

    def test_export_contains_all_users_events(self):
        with tempfile.TemporaryDirectory() as temp:
            journal = Path(temp) / "shared_journal.jsonl"
            export = Path(temp) / "journal.txt"
            u1 = EventLogger(journal)
            u1.set_user("utilisateur1")
            u1.add("USER1_FILE_DISCOVERED", "U001", "NAME=demo.txt")
            u2 = EventLogger(journal)
            u2.set_user("utilisateur2")
            u2.add("RESTORE_SELECTED", "U001", "SUCCESS")
            saved = u2.save(export)
            text = saved.read_text(encoding="utf-8")
            self.assertIn("USER=utilisateur1", text)
            self.assertIn("USER=utilisateur2", text)


if __name__ == "__main__":
    unittest.main()
