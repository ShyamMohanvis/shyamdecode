"""
Syncs real EP018 and EP017 artifacts, QA reports, defects, benchmarks,
learnings, pre-script briefs, and script benchmarks into RetentionStore (D1-compatible).
Never fabricates audience analytics.
"""

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(ROOT / "retention_studio"))

from learning_memory import record_learning
from pre_script_brief import generate_pre_script_brief
from retention_store import RetentionStore, sha256_file
from script_engine import generate_and_select_scripts


def main():
    store = RetentionStore()
    ts = int(time.time())

    ep18 = ROOT / "episodes" / "ep018-ai-workflow-system"
    ep17 = ROOT / "episodes" / "ep017-claude-free-models"

    # 1. Register real EP018 & EP017 reels
    base18 = ep18 / "qa_runs" / "ep018_baseline_frozen.mp4"
    cand18 = ep18 / "outputs" / "ep018_v2_candidate.mp4"
    base17 = ep17 / "ep017_claude_free_models_master_voice.mp4"
    cand17 = ep17 / "ep017_v2_cross.mp4"

    store.register_reel("EP018:baseline", "EP018", "baseline_frozen", "@shyam.decode", "instagram", "showcase", sha256_file(base18), 40.867, "ARCHIVED", hook_type="pain_command", cta_keyword="WORKFLOW")
    store.register_reel("EP018:c2_yt", "EP018", "c2_decode_v2", "@shyamdecoded", "youtube", "showcase", sha256_file(cand18), 39.133, "SCHEDULED", media_id="vT80bJx0RNI", hook_type="dual_proof", cta_keyword="WORKFLOW")
    store.register_reel("EP018:c2_ig", "EP018", "c2_decode_v2", "@shyam.decode", "instagram", "showcase", sha256_file(cand18), 39.133, "SCHEDULED", hook_type="dual_proof", cta_keyword="WORKFLOW")
    store.register_reel("EP017:baseline", "EP017", "baseline", "@shyam.decode", "instagram", "tutorial", sha256_file(base17), 35.033, "PUBLISHED", hook_type="60s_free_setup", cta_keyword="CLAUDE")
    store.register_reel("EP017:v2_cross", "EP017", "v2_cross_test", "@shyam.decode", "instagram", "tutorial", sha256_file(cand17), 35.020, "DRAFT", hook_type="60s_free_setup", cta_keyword="CLAUDE")

    # 2. Record real defects & benchmarks
    store.execute(
        """INSERT OR REPLACE INTO defect_tracker (defect_id, episode_id, gate_id, severity, status, timecode, root_cause, evidence_path, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        ("DEF-EP018-01", "EP018", "narration_complete", "CRITICAL", "REPAIRED", "38.00-40.87", "Chunk 12_loop ended with 'aur time bachana hai toh...'", str(ep18 / "audio_v2" / "voice_timestamps_v2.json"), ts),
    )
    store.execute(
        """INSERT OR REPLACE INTO defect_tracker (defect_id, episode_id, gate_id, severity, status, timecode, root_cause, evidence_path, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        ("DEF-EP018-02", "EP018", "cta_fulfillment", "HIGH", "BLOCKED", "32.44-39.15", "WORKFLOW Comment-to-DM automation Paused/Draft on worker; live IG DM test pending", str(ep18 / "distribution-package" / "ig_comment_dm_workflow_inactive_proof.png"), ts),
    )
    store.execute(
        """INSERT OR REPLACE INTO defect_tracker (defect_id, episode_id, gate_id, severity, status, timecode, root_cause, evidence_path, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        ("DEF-EP018-03", "EP018", "audio_listening", "MEDIUM", "OPEN", "00.00-39.15", "Human bilingual phone-speaker listening sign-off pending", str(ep18 / "qa_runs" / "ep018_phone_listening_checklist.md"), ts),
    )

    comp18 = json.loads((ep18 / "qa_runs" / "comparison_c2.json").read_text(encoding="utf-8"))
    m18 = {x["metric"]: x for x in comp18["metrics"]}
    store.execute(
        """INSERT OR REPLACE INTO reel_benchmarks (run_id, episode_id, baseline_sha256, candidate_sha256, policy_version, decision, duration_delta, lufs_candidate, true_peak_candidate, max_cps_candidate, low_change_delta, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        ("BM-EP018-C2", "EP018", comp18["baseline_sha256"], comp18["candidate_sha256"], "2.0.0", comp18["decision"], m18["duration"]["delta"], m18["audio.lufs"]["candidate"], m18["audio.true_peak_dbtp"]["candidate"], m18["captions.max_cps"]["candidate"], m18["motion.low_change_fraction"]["delta"], ts),
    )

    comp17 = json.loads((ep17 / "ep017_cross_comparison.json").read_text(encoding="utf-8"))
    m17 = {x["metric"]: x for x in comp17["metrics"]}
    store.execute(
        """INSERT OR REPLACE INTO reel_benchmarks (run_id, episode_id, baseline_sha256, candidate_sha256, policy_version, decision, duration_delta, lufs_candidate, true_peak_candidate, max_cps_candidate, low_change_delta, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        ("BM-EP017-V2", "EP017", comp17["baseline_sha256"], comp17["candidate_sha256"], "2.0.0", comp17["decision"], m17["duration"]["delta"], m17["audio.lufs"]["candidate"], m17["audio.true_peak_dbtp"]["candidate"], m17["captions.max_cps"]["candidate"], m17["motion.low_change_fraction"]["delta"], ts),
    )

    store.execute(
        """INSERT OR REPLACE INTO release_gates (gate_run_id, episode_id, video_sha256, policy_sha256, engine_sha256, release_status, unknown_checks, report_path, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        ("RG-EP018-C2", "EP018", comp18["candidate_sha256"], "dc426eded9a61994d974f214713393e073f88fd0677c4f97993c7baeec1d39d9", "55e67ee31adef0ac5b0ffaba7f8d1ca0075268c5f89306d4ed3273a6b9fc2a74", "BLOCKED", json.dumps(["audio_listening", "cta_fulfillment"]), str(ep18 / "qa_runs" / "release_c2.json"), ts),
    )

    # 3. Record initial L1/L2 production learnings (honest sample sizes, zero fabricated retention)
    record_learning(
        store, "LRN-CAPTION-CPS", "caption_readability", "L2_REPEATED_ASSOCIATION", "all", 2, 0.75,
        "Both EP018 and EP017 contained >17 CPS cues until pre-render validate_and_export_srt enforced splitting.",
        "None observed", "Validate and split all Hinglish captions to <=17 CPS and <=42 chars/line before render.", "QA-Agent-V2"
    )
    record_learning(
        store, "LRN-HOOK-PROOF", "hook_effectiveness", "L1_OBSERVATION", "tutorial,showcase", 2, 0.55,
        "EP018 baseline had PRIVATE REVIEW banner on Frame 0; EP018 C2 and EP017 show clean 0-3s output.",
        "Audience 3s retention not yet measured via live Insights.", "Open 0-3s with clean verified output inside 3:4 Frame-0 safe zone.", "QA-Agent-V2"
    )

    # 4. Run real Pre-Script Brief + 3-Candidate Script Benchmark on EP018
    brief = generate_pre_script_brief(
        store, "EP018", "1 AI Workflow = 2 Pages (Shyam Decode + PramaanKatha)", "showcase",
        evidence_paths=[str(ep18 / "outputs" / "ep018_v2_qa_sheet.png"), str(ep18 / "distribution-package" / "yt_scheduled_confirmation_ep018.png")],
        out_json=ep18 / "qa_runs" / "ep018_pre_script_brief.json",
    )
    script_rep = generate_and_select_scripts(store, brief["brief_id"], out_json=ep18 / "qa_runs" / "ep018_script_eval.json")

    # 5. Export Sheets sync preview
    tabs = store.export_tabs()
    out_sync = ROOT / "retention_studio" / "sheets_sync_preview.json"
    out_sync.write_text(json.dumps({"authoritativeSource": "D1/SQLite Local Mirror", "tabs": {k: len(v) for k, v in tabs.items()}}, indent=2), encoding="utf-8")
    print("SYNC COMPLETE:", brief["brief_id"], "Selected:", script_rep["selected_candidate"])
    print("Sheets tab row counts:", json.dumps({k: len(v) for k, v in tabs.items()}))


if __name__ == "__main__":
    main()
