# BENCHMARK_REPORT.md — Measured Production Benchmarks

Measured via `python scripts/run_production_benchmark.py` on `prod-hardening`.

---

## 1. Full 48.0s Shyam Decode Reel (`editorial_v4` — Chromium CDP + GSAP/SVG + FFmpeg)

- **Specification:** `1080×1920`, `30.000 fps`, `1440` frames, `H.264` (`libx264`, `yuv420p`, `bt709`) + `AAC` (`48 kHz`, `-15.0 LUFS`).
- **Techniques Covered:** Kinetic typography, animated UI demo, cost comparison diagram, 6-phase multi-scene storytelling, parallax dot-grid + camera pan/scale, SVG morphing + traveling node, and audio-synced Latin Hinglish captions.
- **Measured Results (Windows 11 Local):**
  - **Total Wall Time:** `90.63s` (`88.55s` renderer, `16.34` avg render fps)
  - **Output Size:** `10,607,110` bytes (`~10.12 MB`)
  - **Peak Node RSS:** `60.86 MB`
  - **Peak JS Heap:** `9.54 MB`
  - **Failed Frames:** `0` (`selfTest_ok: true`, `dom_inspect_issues: 0`)
  - **QA Verdict (`scripts/qa_visual_audit.py`):** `PASS` (`technical_defects: []`)
- **Measured Results (Linux CI `ubuntu-latest`, Run `50047181099`):**
  - **Total Wall Time:** `161.65s` (`159.60s` renderer, `9.07` avg render fps)
  - **Output Size:** `10,438,001` bytes (`~9.95 MB`)
  - **Peak Node RSS:** `76.35 MB`
  - **Peak JS Heap:** `9.54 MB`
  - **Failed Frames:** `0` (`selfTest_ok: true`, `dom_inspect_issues: 0`)
  - **QA Verdict (`scripts/qa_visual_audit.py`):** `PASS` (`technical_defects: []`)
- **Visual Inspection:** 3×3 contact sheet (`benchmark_contact_sheet.jpg`) inspected — zero clipping, zero tofu, `>=150px` clearance gap verified.

---

## 2. Engine A CPU Sample (`viral_motion_engine.py` — Pure Python Pillow + FFmpeg)

- **Specification:** `5.0s` (`150` frames), `1080×1920 @ 30fps`, `H.264`.
- **Measured Render Time:** `4.97s` (Windows) / `8.02s` (Linux CI)
- **Output Size:** `41,268` bytes (Windows) / `40,908` bytes (Linux CI)

---

## 3. Sequential (`concurrency=1`) vs Parallel (`concurrency=2`) Scene Workload

12.0s draft workload (`s01` 5s + `s02` 7s @ `540×960`, `30fps`):

| Mode | Concurrency | Wall Time | Peak Node RSS / Worker | Speedup |
| :--- | :--- | :--- | :--- | :--- |
| **Sequential** | `1` | `91.06s` | `60.67 MB` | `1.00×` |
| **Parallel** | `2` | `45.83s` | `62.56 MB` | `1.99×` |

> **Muse Cloud Note:** `editorial_v4/pipeline.py` clamps default concurrency to `<= 2` and automatically falls back to `concurrency = 1` when Linux `/proc/meminfo` `MemAvailable < 2.50 GiB`.
