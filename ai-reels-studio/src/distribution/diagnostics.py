"""Automated Diagnostic Engine and Experiment Log Manager for Shyam Decode.

Evaluates post-publication metrics to generate hypotheses for future productions:
- Low early retention (<65% at 3s) -> Investigate opening visual & claim speed
- High views but low shares -> Investigate practical utility & takeaway sharpness
- High shares but low follows -> Investigate channel positioning & follow CTA
- High comments but low resource delivery -> Investigate CTA clarity & delivery link
- YouTube discovery > Instagram reach -> Investigate format and search-versus-feed audience difference
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

EXPERIMENTS_LOG_PATH = Path(__file__).resolve().parents[2] / "config" / "experiments.json"


class AnalyticsDiagnostics:
    """Hypothesis-driven diagnostic analyzer."""

    def __init__(self, thresholds: Optional[Dict[str, float]] = None):
        self.thresholds = thresholds or {
            "low_retention_3s_pct": 65.0,
            "low_share_to_view_ratio": 0.015,
            "low_follow_conversion_ratio": 0.005,
            "low_resource_delivery_ratio": 0.20,
        }

    def diagnose_video_performance(self, metrics: Dict[str, Any]) -> List[Dict[str, str]]:
        """Evaluate raw or median metrics and produce actionable creative hypotheses."""
        hypotheses = []

        views = metrics.get("views") or 0
        shares = metrics.get("shares") or 0
        follows = metrics.get("follows") or 0
        comments = metrics.get("comments") or 0
        link_deliveries = metrics.get("link_deliveries") or 0
        retention_3s = metrics.get("retention_3s")

        # 1. Early Retention Diagnosis
        if retention_3s is not None and retention_3s < self.thresholds["low_retention_3s_pct"]:
            hypotheses.append({
                "area": "EARLY_RETENTION",
                "observation": f"3-second retention is {retention_3s:.1f}%, below target {self.thresholds['low_retention_3s_pct']}%.",
                "hypothesis": "Opening frame artwork lacks instant clarity, or spoken hook introduces topic too slowly.",
                "test_action": "Lead with visible code result within the first 1.5 seconds in the next episode.",
            })

        # 2. Shareability Diagnosis
        if views > 500:
            share_ratio = shares / views
            if share_ratio < self.thresholds["low_share_to_view_ratio"]:
                hypotheses.append({
                    "area": "SHAREABILITY",
                    "observation": f"Share-to-view ratio is {share_ratio:.3f}, below benchmark {self.thresholds['low_share_to_view_ratio']}.",
                    "hypothesis": "Video explains concepts well but lacks a concrete takeaway or bookmark-worthy tool comparison.",
                    "test_action": "Add an explicit side-by-side architecture comparison or pricing breakdown at 35s.",
                })

        # 3. Follow Conversion Diagnosis
        if shares > 50:
            follow_ratio = follows / max(1, shares)
            if follow_ratio < self.thresholds["low_follow_conversion_ratio"]:
                hypotheses.append({
                    "area": "FOLLOW_CONVERSION",
                    "observation": f"High shares ({shares}) but low follow conversion ({follows}).",
                    "hypothesis": "Viewers find specific tool useful but do not perceive ongoing channel value.",
                    "test_action": "Emphasize channel positioning ('Engineering-first AI breakdowns') in pinned comment and outro.",
                })

        # 4. Resource Delivery Diagnosis
        if comments > 20:
            delivery_ratio = link_deliveries / comments
            if delivery_ratio < self.thresholds["low_resource_delivery_ratio"]:
                hypotheses.append({
                    "area": "RESOURCE_DELIVERY",
                    "observation": f"Comment volume is {comments}, but link deliveries are only {link_deliveries} ({delivery_ratio:.1%}).",
                    "hypothesis": "Viewers commented the trigger keyword but missed the link in the bio/pinned comment.",
                    "test_action": "Ensure pinned comment prominently displays the direct public guide link.",
                })

        if not hypotheses:
            hypotheses.append({
                "area": "HEALTHY_BASELINE",
                "observation": "Performance metrics meet or exceed established cohort benchmarks.",
                "hypothesis": "Current balance of visual demonstration and pacing resonates with developer audience.",
                "test_action": "Maintain current editorial pacing while continuing safe iterative testing.",
            })

        return hypotheses


class ExperimentLogManager:
    """Logs and tracks controlled creative experiments across episodes."""

    def __init__(self, log_path: Optional[Path] = None):
        self.log_path = log_path or EXPERIMENTS_LOG_PATH
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.log_path.exists():
            self._save([])

    def _load(self) -> List[Dict[str, Any]]:
        try:
            return json.loads(self.log_path.read_text(encoding="utf-8"))
        except Exception:
            return []

    def _save(self, data: List[Dict[str, Any]]) -> None:
        self.log_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def log_experiment(
        self,
        experiment_id: str,
        episode_id: str,
        hypothesis: str,
        variant_a: str,
        variant_b: str,
        metric_tracked: str,
    ) -> Dict[str, Any]:
        """Record a newly planned experiment."""
        records = self._load()
        entry = {
            "experiment_id": experiment_id,
            "episode_id": episode_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "hypothesis": hypothesis,
            "variant_a": variant_a,
            "variant_b": variant_b,
            "metric_tracked": metric_tracked,
            "status": "PLANNED",
            "result": None,
        }
        records.append(entry)
        self._save(records)
        return entry
