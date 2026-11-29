"""Unit tests for DICOM TID 1500 SR exporter with SHA-256 CQI provenance (Task #77)."""

import unittest

from research.dicom_sr_exporter import (
    QUSMeasurementPacket,
    build_dicom_tid1500_json,
    compute_cqi_provenance_sha256,
)


class TestDicomSrProvenance(unittest.TestCase):
    def test_embedded_sha256_provenance_in_tid1500(self) -> None:
        pkt = QUSMeasurementPacket(
            study_uid="2.25.7701",
            series_uid="2.25.7702",
            sos_m_s=1541.5,
            attenuation_db_cm_mhz=0.52,
            cqi_score=0.91,
            curvature_radius_mm=60.0,
            timestamp_utc="20261129105000",
        )
        expected_hash = compute_cqi_provenance_sha256(pkt)
        sr = build_dicom_tid1500_json(pkt)
        sha_items = [
            item
            for item in sr["ContentSequence"]
            if item["ConceptNameCodeSequence"][0]["CodeValue"] == "E001-SHA256"
        ]
        self.assertEqual(len(sha_items), 1)
        self.assertEqual(sha_items[0]["TextValue"], expected_hash)
        self.assertEqual(len(expected_hash), 64)

    def test_blocks_low_cqi_export(self) -> None:
        pkt = QUSMeasurementPacket(
            study_uid="2.25.7703",
            series_uid="2.25.7704",
            sos_m_s=1488.0,
            attenuation_db_cm_mhz=0.95,
            cqi_score=0.35,
            curvature_radius_mm=45.0,
        )
        with self.assertRaises(ValueError):
            build_dicom_tid1500_json(pkt)


if __name__ == "__main__":
    unittest.main()
