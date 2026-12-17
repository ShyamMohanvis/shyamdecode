"""Normalize authorized export rows while preserving unavailable values."""
from collections import defaultdict
from datetime import datetime
from statistics import median

METRICS=("views","reach","impressions","watch_seconds","retention","likes","comments",
         "shares","saves","profile_visits","follows","link_deliveries","clicks")


def compare_cohorts(rows):
    """Compare authorized analytics by topic and hook type, preserving UNKNOWN for missing metrics."""
    by_topic_and_hook = defaultdict(list)
    for row in rows:
        topic = row.get("topic") or "UNKNOWN"
        hook_type = row.get("hook_type") or row.get("hook") or "UNKNOWN"
        by_topic_and_hook[(topic, hook_type)].append(row)

    comparisons = []
    for (topic, hook_type), items in sorted(by_topic_and_hook.items()):
        summary = {
            "topic": topic,
            "hook_type": hook_type,
            "sample_size": len(items),
            "metrics": {},
            "causality_caveat": "Correlation does not prove causation; descriptive benchmark only.",
        }
        for m in ("retention", "shares", "saves", "comments", "follows", "link_deliveries"):
            values = [r[m] for r in items if r.get(m) is not None]
            summary["metrics"][m] = {
                "median": median(values) if values else "UNKNOWN",
                "available": len(values),
            }
        comparisons.append(summary)
    return comparisons


def weekly(rows):
    groups=defaultdict(list)
    for row in rows:
        age=(datetime.fromisoformat(row["observed_at"])-datetime.fromisoformat(row["posted_at"])).total_seconds()/86400
        if age<0: raise ValueError("Observation precedes publication")
        groups[row["platform"],min(int(age),7)].append(row)
    results=[]
    for (platform,age),items in sorted(groups.items()):
        metrics={}
        for k in METRICS:
            values=[r[k] for r in items if r.get(k) is not None]
            metrics[k]={"median":median(values) if values else None,"available":len(values)}
        results.append({"platform":platform,"post_age_days":age if age<7 else "7+",
                        "count":len(items),"metrics":metrics,
                        "observations":[{"hook":r.get("hook"),"topic":r.get("topic"),
                                         "views":r.get("views"),"shares":r.get("shares"),
                                         "dropoff":r.get("dropoff"),"clicks":r.get("clicks")}
                                        for r in items]})
    return results
