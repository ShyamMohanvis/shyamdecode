"""
Executable Publishing & Final-Export Gate for Shyam Decode Reels.
Blocks draft, modified, stale, or unverified candidates from entering publishing queues.
"""

import argparse
import sys
from pathlib import Path

TEMPLATES_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TEMPLATES_DIR))
from shyam_decode_v2_core import enforce_publish_gate, validate_attention_plan


def main():
    ap = argparse.ArgumentParser(description="Fail-closed Shyam Decode publishing gate")
    ap.add_argument("--video", required=True, help="Final encoded MP4 path")
    ap.add_argument("--report", required=True, help="qa.py audit JSON report path")
    ap.add_argument("--captions", required=True, help="Exact rendered SRT path")
    ap.add_argument("--review", required=True, help="Evidence-bound review JSON path")
    ap.add_argument("--attention-plan", help="Optional DECODE attention_plan.json to require PLAN_PASS_NOT_RELEASE")
    args = ap.parse_args()

    try:
        report = enforce_publish_gate(args.video, args.report, args.captions, args.review)
        if args.attention_plan:
            validate_attention_plan(Path(args.attention_plan), require_pass=True)
        print(f"PUBLISH_GATE_PASS: episode={report['episode']} video_sha256={report['video_sha256']}")
        return 0
    except Exception as exc:
        print(f"PUBLISH_GATE_BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
