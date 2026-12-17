"""Validate this brand's analytics and experiment receipt using local evidence only."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
import sys

CONFIG = json.loads((Path(__file__).resolve().parents[1] / "brand.json").read_text(encoding="utf-8"))
BRAND = CONFIG["brand_id"]
ACCOUNT = CONFIG["handle"]
SOURCE = "meta_insights"
WORKBOOK = "1L70bGrKvyrGeNoU4PAILNBPnPa__soMHgxH56U1cY5w"
FIELDS = ("reach", "views", "average_watch_seconds", "skip_rate_percent", "saves", "shares", "attributed_follows")
VARIABLES = ("hook", "topic", "pacing", "cta")
WINDOWS = (24, 48, 72, 168)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def timestamp(value):
    require(isinstance(value, str), "Timestamp must be an ISO string")
    result = datetime.fromisoformat(value)
    require(result.tzinfo is not None, "Timestamp must include a timezone")
    return result


def scoped_id(value):
    return isinstance(value, str) and value.startswith(BRAND + "|") and bool(value[len(BRAND) + 1:].strip())


def media_id(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9]{8,30}", value) is not None


def amounts(record):
    require(isinstance(record, dict) and set(record) == set(FIELDS), "Metric schema changed")
    for key, value in record.items():
        if value is None:
            continue
        require(type(value) in (int, float) and math.isfinite(value) and value >= 0, "Invalid numeric metric")
        if key == "skip_rate_percent":
            require(value <= 100, "Invalid skip percentage")
        if key not in ("skip_rate_percent", "average_watch_seconds"):
            require(type(value) is int, "Count must be an integer")
    return record


def compare_observations(rows):
    require(isinstance(rows, list), "Prior observations must be a list")
    keys = set()
    eligible = []
    for row in rows:
        require(row.get("account") == ACCOUNT and media_id(row.get("media_id")), "Foreign or invalid media")
        window = row.get("window_hours")
        require(window is None or type(window) is int and window in WINDOWS, "Unsupported comparison window")
        key = (row["media_id"], window)
        require(key not in keys, "Duplicate media and window")
        keys.add(key)
        amounts(row.get("metrics"))
        if row.get("trial_status") not in (None, "verified_trial", "verified_standard"):
            raise ValueError("Unverified Trial classification")
        if row.get("trial_status") is not None:
            require(bool(row.get("trial_evidence")), "Trial classification requires manual evidence")
        if window and not row.get("published_evidence"):
            raise ValueError("Matched window requires publication evidence")
        if window and row.get("cohort") and type(row.get("duration_seconds")) in (int, float):
            if 0 < row["duration_seconds"] <= 180:
                eligible.append(row)
    return eligible


def validate(receipt, now=None):
    now = now or datetime.now(timezone.utc)
    require(receipt.get("brand") == BRAND and receipt.get("account") == ACCOUNT, "Wrong brand or account")
    require(scoped_id(receipt.get("experiment_id")), "Invalid experiment ID")
    evidence = receipt.get("analytics", {})
    require(evidence.get("workbook_id") == WORKBOOK and evidence.get("source") == SOURCE, "Wrong analytics source")
    fetched = timestamp(evidence.get("fetched_at"))
    complete = timestamp(evidence.get("completed_at"))
    require(0 <= (now - fetched).total_seconds() <= 24 * 3600, "Workbook read is stale or future-dated")
    require(0 <= (fetched - complete).total_seconds() <= 48 * 3600 and
            0 <= (now - complete).total_seconds() <= 48 * 3600, "Account data is stale or future-dated")
    require(evidence.get("health") == "Healthy", "Account synchronization is not complete")
    require(bool(receipt.get("research_findings")), "Record competitor research and gaps")
    eligible = compare_observations(receipt.get("prior_observations"))
    plan = receipt.get("experiment", {})
    require(plan.get("variable") in VARIABLES and plan.get("primary_metric") in FIELDS and
            type(plan.get("window_hours")) is int and plan["window_hours"] in WINDOWS, "Choose a variable, metric and observation window")
    require(all(isinstance(plan.get(field), str) and plan[field].strip() for field in
                ("hypothesis", "baseline", "variant", "controls")), "Pre-register hypothesis, baseline, variant and controls")
    decisions = receipt.get("script_decisions")
    require(isinstance(decisions, list) and decisions and all(
        isinstance(row, dict) and all(isinstance(row.get(field), str) and row[field].strip()
             for field in ("evidence", "applied", "limitation")) for row in decisions), "Record evidence-linked script decisions and limits")

    observed = receipt.get("published_result")
    comparison = None
    if observed is not None:
        require(isinstance(observed, dict) and observed.get("account") == ACCOUNT and media_id(observed.get("media_id")),
                "Published result must belong to this account")
        require(scoped_id(receipt.get("idea_id")) and bool(observed.get("published_evidence")) and
                observed.get("window_hours") == plan["window_hours"], "Publication evidence, idea ID and planned window required")
        metrics = amounts(observed.get("metrics"))
        duration = observed.get("duration_seconds")
        cohort = observed.get("cohort")
        if type(duration) in (int, float) and 0 < duration <= 180 and cohort:
            field = plan["primary_metric"]
            baseline = [row["metrics"][field] for row in eligible if row["cohort"] == cohort and
                        row["window_hours"] == plan["window_hours"] and row["media_id"] != observed["media_id"] and
                        abs(row["duration_seconds"] - duration) <= duration * 0.2 and row["metrics"][field] is not None]
            if baseline and metrics[field] is not None:
                from statistics import median
                reference = median(baseline)
                comparison = {"metric": field, "window_hours": plan["window_hours"], "n": len(baseline),
                              "baseline_median": reference, "observed": metrics[field],
                              "difference": metrics[field] - reference, "interpretation": "descriptive, not causal"}
    return {"brand": BRAND, "account": ACCOUNT, "experiment_id": receipt["experiment_id"],
            "state": "published" if observed is not None else "planned",
            "prior_observations": len(receipt["prior_observations"]), "matched_window_candidates": len(eligible),
            "comparison": comparison}



def fetch_account_analytics(api):
    """Read only the production analytics tabs needed for this account."""
    result = api.values().batchGet(
        spreadsheetId=WORKBOOK,
        ranges=["'Instagram_Performance'!A3:V", "'System_Health'!A3:M"],
        valueRenderOption="UNFORMATTED_VALUE",
    ).execute()
    require(result.get("spreadsheetId") == WORKBOOK, "Unexpected analytics workbook")
    values = result.get("valueRanges", [])
    require(len(values) == 2, "Missing analytics range")
    performance, health = (item.get("values", []) for item in values)
    require(performance and health, "Missing analytics headers")

    performance_fields = {
        "reach": "reach", "views": "views", "average_watch_seconds": "ig_reels_avg_watch_time",
        "skip_rate_percent": "reels_skip_rate", "saves": "saved", "shares": "shares", "attributed_follows": "follows",
    }
    performance_required = {"account", "dimension", "media_product_type", "ingested_at", "insight_status", *performance_fields.values()}
    health_required = {"source", "account", "last_complete_at", "health", "instagram_export_truncated"}
    require(performance_required <= set(performance[0]) and health_required <= set(health[0]), "Analytics schema changed")

    def records(table):
        return [dict(zip(table[0], row)) for row in table[1:] if row]

    own_health = [row for row in records(health) if row.get("source") == SOURCE]
    require(len(own_health) == 1 and own_health[0].get("account") == ACCOUNT, "Wrong account health row")
    state = own_health[0]
    truncated = state.get("instagram_export_truncated")
    complete_export = truncated is False or isinstance(truncated, str) and truncated.lower() == "false"
    require(state.get("health") == "Healthy" and complete_export,
            "Account analytics are incomplete, stale or truncated")
    complete = state.get("last_complete_at")
    require(type(complete) in (int, float) and complete > 0, "Missing complete source timestamp")
    now = datetime.now(timezone.utc)
    completed = datetime.fromtimestamp(complete, timezone.utc)
    require(0 <= (now - completed).total_seconds() <= 48 * 3600, "Account data is stale or future-dated")

    latest = {}
    for row in records(performance):
        if (row.get("account") != ACCOUNT or row.get("insight_status") != "collected" or
                row.get("media_product_type") != "REELS" or not media_id(row.get("dimension"))):
            continue
        ingested = row.get("ingested_at")
        if type(ingested) not in (int, float) or not 0 < ingested <= complete:
            continue
        key = str(row["dimension"])
        prior = latest.get(key)
        if prior is not None and prior["ingested_at"] >= ingested:
            continue
        metrics = {
            field: row.get(column) if row.get(column) not in (None, "") else None
            for field, column in performance_fields.items()
        }
        if metrics["average_watch_seconds"] is not None:
            metrics["average_watch_seconds"] /= 1000
        latest[key] = {
            "account": ACCOUNT, "media_id": key, "ingested_at": ingested,
            "window_hours": None, "duration_seconds": None, "trial_status": None, "metrics": amounts(metrics),
        }
    return {
        "analytics": {"workbook_id": WORKBOOK, "source": SOURCE, "health": "Healthy",
                      "fetched_at": now.isoformat(), "completed_at": completed.isoformat()},
        "prior_observations": list(latest.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(validate(json.loads(args.receipt.read_text(encoding="utf-8-sig"))), indent=2))
    except (ValueError, OSError, TypeError, AttributeError, KeyError) as error:
        print(f"LEARNING HOLD: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
