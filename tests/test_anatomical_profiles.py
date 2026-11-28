"""Unit tests for whole-body anatomical profiles and @require_cqi AI firewall."""

import unittest

from research.anatomical_profiles import (
    ANATOMICAL_PROFILES,
    get_anatomical_profile,
    require_cqi,
)
from research.dicom_sr_exporter import QUSMeasurementPacket


@require_cqi(min_score=0.80)
def dummy_ai_biomarker_classifier(packet: QUSMeasurementPacket) -> str:
    return f"VERIFIED_INFERENCE:{packet.sos_m_s:.1f}"


class TestAnatomicalProfilesAndFirewall(unittest.TestCase):
    def test_all_eight_anatomical_systems_present(self) -> None:
        self.assertEqual(len(ANATOMICAL_PROFILES), 8)
        msk = get_anatomical_profile("MSK_TENDON")
        self.assertEqual(msk.curvature_radius_range_mm, (20.0, 65.0))
        self.assertGreaterEqual(msk.recommended_cqi_threshold, 0.80)

    def test_ai_firewall_blocks_poor_coupling_and_allows_coupled(self) -> None:
        bad_pkt = QUSMeasurementPacket(
            study_uid="2.25.801",
            series_uid="2.25.802",
            sos_m_s=1510.0,
            attenuation_db_cm_mhz=0.70,
            cqi_score=0.41,
            curvature_radius_mm=30.0,
        )
        with self.assertRaises(ValueError):
            dummy_ai_biomarker_classifier(bad_pkt)

        good_pkt = QUSMeasurementPacket(
            study_uid="2.25.803",
            series_uid="2.25.804",
            sos_m_s=1645.0,
            attenuation_db_cm_mhz=0.62,
            cqi_score=0.87,
            curvature_radius_mm=30.0,
        )
        self.assertEqual(dummy_ai_biomarker_classifier(good_pkt), "VERIFIED_INFERENCE:1645.0")


if __name__ == "__main__":
    unittest.main()
