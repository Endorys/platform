"""
ENDORYS Platform — Interactive Bench Capture Logger (Tasks #21, #90, #22-#26)

Prompts for raw Philips PM3232 oscilloscope measurements (total arrival time,
boundary reflection V_bound, bulk packet V_bulk, and water temperature),
subtracts the 3.70 us two-wall acrylic standoff via THROUGH_ACRYLIC_TANK,
computes empirical Speed-of-Sound (SoS) and CQI, and appends directly to
protocol_e001_empirical.csv for Form 2 table generation.
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from research.phantom_presets import correct_tank_tof_us, get_preset


def expected_water_sos_m_s(temp_c: float) -> float:
    """Bilaniuk & Wong / Lubbers-Graaff pure water Speed-of-Sound approximation."""
    return 1402.385 + 5.0388 * temp_c - 0.05799 * (temp_c**2)


def log_measurement(output_csv: Path = Path("protocol_e001_empirical.csv")) -> None:
    preset = get_preset("THROUGH_ACRYLIC_TANK")
    print(f"\n=== ENDORYS Protocol E001 Bench Logger ({preset.preset_id}) ===")
    print(f"Inner Cavity: {preset.inner_path_mm:.1f} mm | Two-Wall Offset: {preset.two_wall_offset_us:.2f} us\n")

    run_label = input("Run / Pair ID (e.g., T90_WATER_PAIR1_C0): ").strip() or "T90_WATER_BASELINE"
    coupling_state = input("Coupling state [coupled/air_gap/tilt/recovery] (default: coupled): ").strip() or "coupled"
    temp_c = float(input("Water temperature in C (default: 25.0): ").strip() or "25.0")
    t_total_us = float(input("PM3232 Total Arrival Time t_total in us (e.g., 103.9): ").strip())
    v_bound_mv = float(input("Boundary Ringing V_bound peak-to-peak in mV (e.g., 120.0): ").strip())
    v_bulk_mv = float(input("Through-Water / Bulk Packet V_bulk peak-to-peak in mV (e.g., 680.0): ").strip())

    t_fluid_us = correct_tank_tof_us(t_total_us, "THROUGH_ACRYLIC_TANK")
    measured_sos_m_s = (preset.inner_path_mm * 1000.0) / t_fluid_us if t_fluid_us > 0 else 0.0
    ref_sos_m_s = expected_water_sos_m_s(temp_c)
    sos_error_pct = abs(measured_sos_m_s - ref_sos_m_s) / ref_sos_m_s * 100.0

    ratio = v_bulk_mv / max(v_bound_mv, 1.0)
    cqi_score = round(min(1.0, max(0.0, ratio / (ratio + 1.0))), 4)

    file_exists = output_csv.exists()
    with output_csv.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "timestamp_utc", "run_label", "coupling_state", "temp_c",
                "t_total_us", "t_fluid_us", "measured_sos_m_s", "ref_sos_m_s",
                "sos_error_pct", "v_bound_mv", "v_bulk_mv", "cqi_score"
            ])
        writer.writerow([
            datetime.now(timezone.utc).isoformat(),
            run_label,
            coupling_state,
            f"{temp_c:.1f}",
            f"{t_total_us:.3f}",
            f"{t_fluid_us:.3f}",
            f"{measured_sos_m_s:.2f}",
            f"{ref_sos_m_s:.2f}",
            f"{sos_error_pct:.3f}",
            f"{v_bound_mv:.1f}",
            f"{v_bulk_mv:.1f}",
            f"{cqi_score:.4f}",
        ])

    print("\n--- Computed Acoustic Metrics ---")
    print(f"Wall-Corrected Water ToF : {t_fluid_us:.3f} us (subtracted {preset.two_wall_offset_us:.2f} us)")
    print(f"Measured Water SoS       : {measured_sos_m_s:.2f} m/s (Ref at {temp_c:.1f} C: {ref_sos_m_s:.2f} m/s | Error: {sos_error_pct:.2f}%)")
    print(f"Empirical CQI Score      : {cqi_score:.4f} ({'ACCEPTED >= 0.70' if cqi_score >= 0.70 else 'REJECTED < 0.70'})")
    print(f"Saved to                 : {output_csv.resolve()}\n")


if __name__ == "__main__":
    log_measurement()
