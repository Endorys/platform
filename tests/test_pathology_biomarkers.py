"""Unit tests for whole-body pathology & quantitative biomarker reference matrix."""

import unittest

from research.pathology_biomarkers import (
    PATHOLOGY_BIOMARKER_MATRIX,
    list_conditions_by_curvatures,
)


class TestPathologyBiomarkerMatrix(unittest.TestCase):
    def test_all_eight_clinical_domains_linked_to_valid_profiles(self) -> None:
        self.assertEqual(len(PATHOLOGY_BIOMARKER_MATRIX), 8)
        for entry in PATHOLOGY_BIOMARKER_MATRIX.values():
            profile = entry.anatomical_profile
            self.assertGreaterEqual(profile.recommended_cqi_threshold, 0.70)

    def test_high_curvature_filter_captures_neonatal_msk_and_plantar(self) -> None:
        sharp_targets = list_conditions_by_curvatures(max_radius_mm=22.0)
        codes = {e.condition_code for e in sharp_targets}
        self.assertIn("MSK_TENDINOPATHY_SARCOPENIA", codes)
        self.assertIn("NEONATAL_HIE_ONSD", codes)
        self.assertIn("DIABETIC_FOOT_LYMPHEDEMA", codes)


if __name__ == "__main__":
    unittest.main()
