# Protocol E001 — Global University Curved-Phantom Benchmark Challenge (Task #83)

M/s Endorys (`UDYAM-KR-03-0786660`, Bengaluru) invites biomedical engineering,
acoustics, and non-destructive testing laboratories worldwide to benchmark
curved-surface quantitative ultrasound repeatability using open reference fixtures.

## Participation Steps
1. Compile `hardware/phantoms/endorys_curved_phantom.scad` (`CC-BY-4.0`) for
   `radius_mm = 35`, `60`, or `90` (`4 perimeter walls`, `20% gyroid infill`).
2. Cast the `1540 m/s` tissue-mimicking gelatin-propanol phantom (`~1.50 MRayl`)
   with `0.5 mm` monofilament targets.
3. Capture 4-state multi-operator sweeps (coupled baseline, induced air-gap,
   angular tilt, and re-seated recovery) and submit results via Pull Request to
   `BENCHMARK_LEADERBOARD.md`.
