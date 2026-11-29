"""Unit tests for Form 2 empirical summary table generator (Task #68C)."""

import unittest

from research.form2_table_generator import summarize_four_state_runs


class TestForm2TableGenerator(unittest.TestCase):
    def test_four_state_cv_reduction(self) -> None:
        records = [
            {"state": "coupled_1", "cqi_score": 0.91, "sos_m_s": 1540.5},
            {"state": "air_gap", "cqi_score": 0.28, "sos_m_s": 1390.0},
            {"state": "tilt_drift", "cqi_score": 0.44, "sos_m_s": 1465.0},
            {"state": "recovery_2", "cqi_score": 0.89, "sos_m_s": 1541.8},
        ]
        summary = summarize_four_state_runs(records, cqi_threshold=0.65)
        self.assertEqual(summary["accepted_frames"], 2)
        self.assertEqual(summary["rejected_frames"], 2)
        self.assertGreater(summary["ungated_cv_percent"], 4.0)
        self.assertLess(summary["gated_cv_percent"], 0.5)


if __name__ == "__main__":
    unittest.main()
