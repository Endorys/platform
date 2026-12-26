"""
ENDORYS Platform — Form 2 Working Example Table Generator (Task #68C)

Converts empirical 4-state curved-phantom bench captures into summary tables
comparing ungated vs. CQI-gated Speed-of-Sound (SoS) Coefficient of Variation (CV%).

License: Apache-2.0 (Software) — Hardware & closed-loop CQI gating patent rights
reserved under Indian Patent Application No. 202641134091 (Patent Pending).
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path
from statistics import mean, stdev


def summarize_four_state_runs(
    state_records: list[dict[str, float | str]],
    cqi_threshold: float = 0.75,
) -> dict[str, float | int]:
    """Computes ungated vs. CQI-gated SoS mean and Coefficient of Variation (CV%)."""
    all_sos = [float(r.get("sos_m_s", r.get("sos_ms", r.get("measured_sos_m_s", 0.0)))) for r in state_records]
    gated_sos = [
        float(r.get("sos_m_s", r.get("sos_ms", r.get("measured_sos_m_s", 0.0))))
        for r in state_records
        if float(r.get("cqi_score", r.get("cqi", 0.0))) >= cqi_threshold
    ]

    ungated_mean = mean(all_sos)
    ungated_cv = (stdev(all_sos) / ungated_mean * 100.0) if len(all_sos) > 1 else 0.0

    gated_mean = mean(gated_sos) if gated_sos else math.nan
    gated_cv = (stdev(gated_sos) / gated_mean * 100.0) if len(gated_sos) > 1 else 0.0

    return {
        "total_frames": len(all_sos),
        "accepted_frames": len(gated_sos),
        "rejected_frames": len(all_sos) - len(gated_sos),
        "ungated_sos_mean_m_s": round(ungated_mean, 2),
        "ungated_cv_percent": round(ungated_cv, 2),
        "gated_sos_mean_m_s": round(gated_mean, 2) if not math.isnan(gated_mean) else 0.0,
        "gated_cv_percent": round(gated_cv, 2),
    }


def load_and_summarize_csv(csv_path: Path, cqi_threshold: float = 0.75) -> dict[str, float | int]:
    """Load rows from log_bench_capture.py CSV and compute Form 2 summary metrics."""
    with csv_path.open("r", encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    if not records:
        raise ValueError(f"No empirical rows found in {csv_path}")
    return summarize_four_state_runs(records, cqi_threshold=cqi_threshold)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("protocol_e001_empirical.csv")
    summary = load_and_summarize_csv(target)
    print("\n=== FORM 2 WORKING EXAMPLE SUMMARY (IN 202641134091) ===")
    for k, v in summary.items():
        print(f"  {k:<24}: {v}")
