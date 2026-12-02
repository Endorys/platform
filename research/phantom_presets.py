"""
ENDORYS Platform — Protocol E001 Standardized Phantom Presets (CIRS & QIBA PEQUS)

Provides reference acoustic impedance, Speed-of-Sound (SoS), attenuation slope,
and curved-interface geometry presets aligned with CIRS Model 040GSE and AIUM-RSNA
QIBA Pulse-Echo Quantitative Ultrasound (PEQUS) phantoms, plus the physical
acrylic bench test chamber calibration profile.

License: Apache-2.0 (Software) — Hardware & closed-loop CQI gating patent rights
reserved under Indian Patent Application No. 202641134091 (Patent Pending).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AcousticPhantomPreset:
    preset_id: str
    standard_ref: str
    sos_m_s: float
    attenuation_db_cm_mhz: float
    acoustic_impedance_mrayl: float
    curvature_radius_mm: float
    description: str
    wall_thickness_mm: float = 0.0
    two_wall_offset_us: float = 0.0
    inner_path_mm: float = 0.0


PHANTOM_PRESETS: dict[str, AcousticPhantomPreset] = {
    "QIBA_PEQUS_LIVER_PLANAR": AcousticPhantomPreset(
        preset_id="QIBA_PEQUS_LIVER_PLANAR",
        standard_ref="AIUM-RSNA QIBA PEQUS Reference",
        sos_m_s=1540.0,
        attenuation_db_cm_mhz=0.50,
        acoustic_impedance_mrayl=1.54,
        curvature_radius_mm=150.0,
        description="Near-planar homogeneous soft-tissue reference (0.50 dB/cm/MHz).",
    ),
    "CIRS_040GSE_CURVED_60MM": AcousticPhantomPreset(
        preset_id="CIRS_040GSE_CURVED_60MM",
        standard_ref="CIRS Model 040GSE / E001 Curved R60",
        sos_m_s=1540.0,
        attenuation_db_cm_mhz=0.70,
        acoustic_impedance_mrayl=1.54,
        curvature_radius_mm=60.0,
        description="Moderate-curvature tissue-mimicking phantom (R=60 mm, 0.70 dB/cm/MHz).",
    ),
    "E001_HIGH_CURVATURE_35MM": AcousticPhantomPreset(
        preset_id="E001_HIGH_CURVATURE_35MM",
        standard_ref="ENDORYS Protocol E001 Stress Benchmark",
        sos_m_s=1540.0,
        attenuation_db_cm_mhz=0.70,
        acoustic_impedance_mrayl=1.54,
        curvature_radius_mm=35.0,
        description="High-curvature peripheral/pediatric geometry stress profile (R=35 mm).",
    ),
    "THROUGH_ACRYLIC_TANK": AcousticPhantomPreset(
        preset_id="THROUGH_ACRYLIC_TANK",
        standard_ref="ENDORYS Physical Bench Chamber (150x150x300 mm, 5 mm PMMA)",
        sos_m_s=1497.0,
        attenuation_db_cm_mhz=0.0022,
        acoustic_impedance_mrayl=1.49,
        curvature_radius_mm=10000.0,
        description="150.0 mm inner water cavity bounded by two 5.0 mm cast acrylic walls (3.70 us two-wall offset, 103.90 us total transit at 25 C).",
        wall_thickness_mm=5.0,
        two_wall_offset_us=3.70,
        inner_path_mm=150.0,
    ),
}


def get_preset(preset_id: str) -> AcousticPhantomPreset:
    key = preset_id.strip().upper()
    if key not in PHANTOM_PRESETS:
        valid = ", ".join(sorted(PHANTOM_PRESETS.keys()))
        raise KeyError(f"Unknown phantom preset '{preset_id}'. Available: {valid}")
    return PHANTOM_PRESETS[key]


def correct_tank_tof_us(measured_total_tof_us: float, preset_id: str = "THROUGH_ACRYLIC_TANK") -> float:
    """Subtract fixed two-wall acrylic standoff delay to isolate pure fluid/sample ToF."""
    preset = get_preset(preset_id)
    return max(0.0, measured_total_tof_us - preset.two_wall_offset_us)
