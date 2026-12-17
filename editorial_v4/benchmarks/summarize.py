"""Print exact verified metrics across Benchmarks A, B, and C."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[2])) / "experimental" / "editorial_v4_benchmarks"


def main() -> None:
    s = json.loads((ROOT / "benchmark_summary.json").read_text(encoding="utf-8"))
    for k in ("A", "B", "C"):
        b = s["benchmarks"][k]
        vr = b["v4_render"]["profile"]
        vq = b["v4_qa"]
        eq = b["existing_qa"]
        print(f"=== {k}: {b['label']} ===")
        print("  V4 profile:", {x: vr[x] for x in (
            "width", "height", "fps", "duration_rendered_s",
            "wall_time_s", "avg_render_fps", "peak_node_rss_mb",
            "peak_js_heap_mb", "selfTest_ok", "dom_inspect_issues",
        )})
        print("  V4 look gates:", [(g["id"], g["status"], g["detail"]) for g in vq["look_gates"]["gates"]], "luma_diff:", vq["look_gates"]["motion_mean_luma_diff"])
        print("  V4 studio tech:", {st: sum(1 for v in vq["studio_tech_status"].values() if v == st) for st in ("PASS", "FAIL", "UNKNOWN")}, "fails:", [kk for kk, v in vq["studio_tech_status"].items() if v == "FAIL"])
        print("  EX look gates:", [(g["id"], g["status"], g["detail"]) for g in eq["look_gates"]["gates"]], "luma_diff:", eq["look_gates"]["motion_mean_luma_diff"])
        print("  EX studio tech:", {st: sum(1 for v in eq["studio_tech_status"].values() if v == st) for st in ("PASS", "FAIL", "UNKNOWN")}, "fails:", [kk for kk, v in eq["studio_tech_status"].items() if v == "FAIL"])


if __name__ == "__main__":
    main()
