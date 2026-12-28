import unittest
from unittest.mock import patch
from calculator import CalculatorFrame
import shared_session


class TwoApplicationTests(unittest.TestCase):
    def test_calculator_allows_basic_math(self):
        self.assertEqual(CalculatorFrame._safe_evaluate("(25 * 4) + 10"), 110)
        self.assertEqual(CalculatorFrame._safe_evaluate("8 / 2"), 4)

    def test_calculator_rejects_non_math_expression(self):
        with self.assertRaises((ValueError, SyntaxError)):
            CalculatorFrame._safe_evaluate("__import__('os').system('echo unsafe')")

    def test_calculator_signal_enables_operator_status(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            session_file = Path(temp) / "session.json"
            with patch.object(shared_session, "SESSION_FILE", session_file), \
                 patch.object(shared_session, "RUNTIME_DIR", Path(temp)):
                shared_session.reset_session()
                self.assertFalse(shared_session.read_status()["active"])
                shared_session.mark_calculation("100")
                status = shared_session.read_status()
                self.assertTrue(status["active"])
                self.assertEqual(status["last_result"], "100")
                self.assertEqual(status["calculation_count"], 1)
                shared_session.heartbeat(True)
                self.assertTrue(shared_session.read_status()["active"])
                shared_session.heartbeat(False)
                self.assertFalse(shared_session.read_status()["active"])


if __name__ == "__main__":
    unittest.main()
