from dataclasses import dataclass, asdict
import hashlib, json, math
from typing import Dict, Any

@dataclass(frozen=True)
class CurvatureRegime:
    regime_id: str
    domain: str
    label: str
    r_min_mm: float
    r_max_mm: float
    z0_min_mrayl: float
    z0_max_mrayl: float
    cqi_gate_threshold: float
    boundary_gate_us: tuple
    bulk_window_us: tuple

TABLE_1_REGIMES: Dict[str, CurvatureRegime] = {
    "REGIME_1_EV_CELLS": CurvatureRegime("REGIME_1_EV_CELLS", "industrial_ndt", "Cylindrical EV Cells 2170/4680", 10.0, 25.0, 1.35, 1.65, 0.78, (0.0, 1.2), (2.0, 14.0)),
    "REGIME_2_NEONATAL_VESSELS": CurvatureRegime("REGIME_2_NEONATAL_VESSELS", "clinical_qus", "Neonatal / Pediatric & Small Vessels", 12.0, 35.0, 1.42, 1.56, 0.80, (0.0, 1.4), (2.5, 25.0)),
    "REGIME_3_CFRP_PIPES": CurvatureRegime("REGIME_3_CFRP_PIPES", "industrial_ndt", "Curved CFRP Wing Spars & Small Pipes", 20.0, 55.0, 1.45, 1.85, 0.76, (0.0, 1.5), (2.2, 18.0)),
    "REGIME_4_BREAST_THYROID_MSK": CurvatureRegime("REGIME_4_BREAST_THYROID_MSK", "clinical_qus", "Breast, Thyroid & Tendon QUS", 35.0, 85.0, 1.44, 1.54, 0.75, (0.0, 1.5), (3.0, 45.0)),
    "REGIME_5_HEPATOBILIARY_WIND": CurvatureRegime("REGIME_5_HEPATOBILIARY_WIND", "multi_domain", "Hepatobiliary, Pleural & Wind Blades", 80.0, 160.0, 1.40, 1.60, 0.70, (0.0, 1.6), (3.0, 65.0)),
}

def compute_standoff_corrected_sos(z_target_m: float, t_echo_s: float, d_eff_m: float, c_strip_mps: float) -> float:
    net_t = t_echo_s - (2.0 * d_eff_m / c_strip_mps)
    if net_t <= 0:
        raise ValueError("Net target transit time must be positive")
    return (2.0 * z_target_m) / net_t

def compute_defect_depth_mm(c_medium_mps: float, t_def_us: float, t_boundary_us: float) -> float:
    dt_s = (t_def_us - t_boundary_us) * 1e-6
    if dt_s < 0:
        raise ValueError("Defect echo must arrive after distal coupling boundary")
    return 0.5 * c_medium_mps * dt_s * 1000.0

def compute_attenuation_slope(a_f_z1: float, a_f_z2: float, z1_cm: float, z2_cm: float, freq_mhz: float) -> float:
    dz = z2_cm - z1_cm
    if dz <= 0 or freq_mhz <= 0 or a_f_z1 <= 0 or a_f_z2 <= 0:
        raise ValueError("Invalid depth interval, frequency, or spectral amplitudes")
    return -20.0 * math.log10(a_f_z2 / a_f_z1) / (2.0 * dz * freq_mhz)

def serialize_provenance_record(regime_id: str, cqi: float, r_mm: float, z0_mrayl: float, d_mm: float, metrics: Dict[str, Any]) -> Dict[str, Any]:
    regime = TABLE_1_REGIMES[regime_id]
    if cqi < regime.cqi_gate_threshold:
        return {"status": "DMA_REJECTED", "regime_id": regime_id, "cqi": round(cqi, 4), "threshold": regime.cqi_gate_threshold}
    standard = "ASTM_E2339_DICONDE" if regime.domain == "industrial_ndt" else "DICOM_SR_TID_1500"
    payload = {"standard": standard, "regime": asdict(regime), "cqi": round(cqi, 4), "radius_mm": r_mm, "z0_mrayl": z0_mrayl, "thickness_mm": d_mm, "metrics": metrics}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload["sha256_provenance"] = hashlib.sha256(canonical).hexdigest()
    payload["status"] = "DMA_ACCEPTED"
    return payload
