import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from operator_app import OperatorConsoleApp


class JournalDisplayDataTests(unittest.TestCase):
    def test_journal_reader_returns_structured_events_for_both_users(self):
        with tempfile.TemporaryDirectory() as temp:
            journal_path = Path(temp) / "shared_journal.jsonl"
            records = [
                {
                    "timestamp": "2026-12-27T15:00:00+01:00",
                    "user": "utilisateur1",
                    "action": "CALCULATION",
                    "identifier": "CALCULATRICE",
                    "result": "EXPRESSION=25*4 RESULT=100",
                },
                {
                    "timestamp": "2026-12-27T15:00:05+01:00",
                    "user": "utilisateur2",
                    "action": "BLOCK_SELECTED",
                    "identifier": "F01",
                    "result": "SUCCESS",
                },
            ]
            journal_path.write_text(
                "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records),
                encoding="utf-8",
            )

            class DummyOperator:
                root = None

            with patch("operator_app.DEFAULT_JOURNAL_PATH", journal_path):
                result = OperatorConsoleApp._read_journal_records(DummyOperator())

            self.assertEqual(len(result), 2)
            self.assertEqual(result[0]["user"], "utilisateur1")
            self.assertEqual(result[0]["action"], "CALCULATION")
            self.assertEqual(result[1]["identifier"], "F01")
            self.assertEqual(result[1]["result"], "SUCCESS")


if __name__ == "__main__":
    unittest.main()
