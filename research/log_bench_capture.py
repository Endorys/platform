"""
ENDORYS Platform — Interactive Bench Capture Logger (Tasks #21, #90, #22-#26)

Prompts for raw Philips PM3232 oscilloscope measurements (total arrival time,
boundary reflection V_bound, bulk packet V_bulk, curvature radius, and water temp),
subtracts the 3.70 us two-wall acrylic standoff via THROUGH_ACRYLIC_TANK (for flat
tank runs), computes empirical Speed-of-Sound (SoS) and CQI (tau = 0.75), and
appends rows matching the Form 2 Empirical Injection Schema (Protocol E001 v0.2.0).
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from research.phantom_presets import correct_tank_tof_us, get_preset

CQI_GATE_THRESHOLD = 0.75


def expected_water_sos_m_s(temp_c: float) -> float:
    """Bilaniuk & Wong / Lubbers-Graaff pure water Speed-of-Sound approximation."""
    return 1402.385 + 5.0388 * temp_c - 0.05799 * (temp_c**2)


def log_measurement(output_csv: Path = Path("protocol_e001_empirical.csv")) -> None:
    preset = get_preset("THROUGH_ACRYLIC_TANK")
    print(f"\n=== ENDORYS Protocol E001 v0.2.0 Bench Logger ({preset.preset_id}) ===")
    print(f"CQI Gate Threshold tau = {CQI_GATE_THRESHOLD:.2f} | Two-Wall Tank Offset = {preset.two_wall_offset_us:.2f} us\n")

    trial_id = input("Trial ID (e.g., T90_WATER_01 or R60_S1_01): ").strip() or "T90_WATER_01"
    coupling_state = (
        input("Coupling state [S1_Coupled_Baseline / S2_Induced_Air_Gap / S3_Angular_Tilt_12deg / S4_Recoupled_Recovery]: ").strip()
        or "S1_Coupled_Baseline"
    )
    radius_mm = float(input("Curvature radius in mm [35 / 60 / 90, or 150 for flat tank] (default: 150): ").strip() or "150")
    path_mm = float(input(f"Acoustic path length in mm (default: {preset.inner_path_mm:.1f}): ").strip() or str(preset.inner_path_mm))
    temp_c = float(input("Fluid/phantom temperature in C (default: 25.0): ").strip() or "25.0")
    t_total_us = float(input("PM3232 Total Arrival Time t_total in us (e.g., 103.9): ").strip())
    v_bound_mv = float(input("Boundary Ringing V_bound peak-to-peak in mV (e.g., 42.5): ").strip())
    v_bulk_mv = float(input("Through-Medium / Bulk Packet V_bulk peak-to-peak in mV (e.g., 318.0): ").strip())

    t_fluid_us = correct_tank_tof_us(t_total_us, "THROUGH_ACRYLIC_TANK")
    sos_ms = (path_mm * 1000.0) / t_fluid_us if t_fluid_us > 0 else 0.0
    ref_sos_m_s = expected_water_sos_m_s(temp_c)
    sos_error_pct = abs(sos_ms - ref_sos_m_s) / ref_sos_m_s * 100.0

    ratio = v_bulk_mv / max(v_bound_mv, 1.0)
    cqi = round(min(1.0, max(0.0, ratio / (ratio + 1.0))), 4)
    gate_accept = 1 if cqi >= CQI_GATE_THRESHOLD else 0

    file_exists = output_csv.exists()
    with output_csv.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "coupling_state", "radius_mm", "trial_id", "v_bound_mv",
                "v_bulk_mv", "cqi", "sos_ms", "gate_accept",
                "timestamp_utc", "temp_c", "t_total_us", "t_fluid_us",
                "ref_sos_m_s", "sos_error_pct"
            ])
        writer.writerow([
            coupling_state,
            f"{radius_mm:.1f}",
            trial_id,
            f"{v_bound_mv:.1f}",
            f"{v_bulk_mv:.1f}",
            f"{cqi:.4f}",
            f"{sos_ms:.2f}",
            gate_accept,
            datetime.now(timezone.utc).isoformat(),
            f"{temp_c:.1f}",
            f"{t_total_us:.3f}",
            f"{t_fluid_us:.3f}",
            f"{ref_sos_m_s:.2f}",
            f"{sos_error_pct:.3f}",
        ])

    print("\n--- Computed Protocol E001 Metrics ---")
    print(f"Wall-Corrected Medium ToF : {t_fluid_us:.3f} us (subtracted {preset.two_wall_offset_us:.2f} us)")
    print(f"Measured SoS              : {sos_ms:.2f} m/s (Pure Water Ref @ {temp_c:.1f} C: {ref_sos_m_s:.2f} m/s)")
    print(f"Empirical CQI (tau=0.75)  : {cqi:.4f} -> {'ACCEPTED (gate_accept=1)' if gate_accept else 'REJECTED (gate_accept=0)'}")
    print(f"Saved to                  : {output_csv.resolve()}\n")


if __name__ == "__main__":
    log_measurement()
