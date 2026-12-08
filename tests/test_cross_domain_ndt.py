import unittest
from research.cross_domain_ndt import (
    TABLE_1_REGIMES, compute_standoff_corrected_sos, compute_defect_depth_mm,
    compute_attenuation_slope, serialize_provenance_record
)

class TestCrossDomainNDT(unittest.TestCase):
    def test_table1_regimes_present(self):
        self.assertEqual(len(TABLE_1_REGIMES), 5)
        self.assertEqual(TABLE_1_REGIMES["REGIME_1_EV_CELLS"].cqi_gate_threshold, 0.78)

    def test_embodiment8_metrology_equations(self):
        sos = compute_standoff_corrected_sos(0.04, 55.948e-6, 0.003, 1500.0)
        self.assertAlmostEqual(sos, 1540.0, delta=1.5)
        z_def = compute_defect_depth_mm(3000.0, 4.1667, 1.5)
        self.assertAlmostEqual(z_def, 4.0, delta=0.05)
        alpha = compute_attenuation_slope(1.0, 0.501187, 1.0, 2.0, 3.0)
        self.assertAlmostEqual(alpha, 1.0, delta=0.02)

    def test_embodiment9_dual_dicom_diconde_gate(self):
        rej = serialize_provenance_record("REGIME_3_CFRP_PIPES", 0.62, 40.0, 1.55, 2.0, {"defect_depth_mm": 4.0})
        self.assertEqual(rej["status"], "DMA_REJECTED")
        acc = serialize_provenance_record("REGIME_3_CFRP_PIPES", 0.88, 40.0, 1.55, 2.0, {"defect_depth_mm": 4.0})
        self.assertEqual(acc["status"], "DMA_ACCEPTED")
        self.assertEqual(acc["standard"], "ASTM_E2339_DICONDE")
        self.assertEqual(len(acc["sha256_provenance"]), 64)

if __name__ == "__main__":
    unittest.main()
