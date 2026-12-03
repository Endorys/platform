import unittest
from research.phantom_presets import correct_tank_tof_us, get_preset
from research.log_bench_capture import expected_water_sos_m_s


class TestTankCalibration(unittest.TestCase):
    def test_through_acrylic_tank_preset_and_offset(self):
        preset = get_preset("THROUGH_ACRYLIC_TANK")
        self.assertEqual(preset.inner_path_mm, 150.0)
        self.assertEqual(preset.wall_thickness_mm, 5.0)
        self.assertAlmostEqual(preset.two_wall_offset_us, 3.70, places=2)
        self.assertAlmostEqual(correct_tank_tof_us(103.90), 100.20, places=2)

    def test_water_sos_reference_at_25c(self):
        sos_25c = expected_water_sos_m_s(25.0)
        self.assertAlmostEqual(sos_25c, 1492.11, places=1)


if __name__ == "__main__":
    unittest.main()
