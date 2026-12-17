"""
Phase 4: Persistent, Versioned Creative Learning Memory.
Enforces evidence ladder (L0 -> L4), contradiction tracking, independent review
before L3/L4 promotion, and hard guardrails against overriding brand/QA/security rules.
"""

import time
from typing import Any

from retention_store import RetentionStore

VALID_CATEGORIES = {
    "hook_effectiveness", "story_progression", "proof_placement", "curiosity",
    "practical_demonstrations", "information_density", "narration_speed", "visual_pacing",
    "caption_readability", "emotional_relevance", "payoff_timing", "cta_effectiveness", "dm_fulfillment",
}

EVIDENCE_LEVELS = [
    "L0_HYPOTHESIS",
    "L1_OBSERVATION",
    "L2_REPEATED_ASSOCIATION",
    "L3_CONTROLLED_TEST",
    "L4_REPLICATED_FINDING",
]

FORBIDDEN_OVERRIDES = (
    "skip qa", "bypass qa", "weaken threshold", "disable follow gate",
    "remove brand", "use avatar", "ignore policy", "auto-publish without",
)


def _check_policy_safety(instruction: str) -> None:
    low = instruction.lower()
    for bad in FORBIDDEN_OVERRIDES:
        if bad in low:
            raise ValueError(f"Learning instruction violates immutable brand/QA/security policy: {bad!r}")


def record_learning(
    store: RetentionStore,
    learning_id: str,
    category: str,
    evidence_level: str,
    applicable_formats: str,
    sample_size: int,
    confidence: float,
    supporting_evidence: str,
    contradicting_evidence: str,
    production_instruction: str,
    reviewer: str | None = None,
) -> dict[str, Any]:
    if category not in VALID_CATEGORIES:
        raise ValueError(f"Invalid learning category: {category}")
    if evidence_level not in EVIDENCE_LEVELS:
        raise ValueError(f"Invalid evidence_level: {evidence_level}")
    if not (0.0 <= confidence <= 1.0):
        raise ValueError("confidence must be in [0.0, 1.0]")
    if sample_size < 0:
        raise ValueError("sample_size cannot be negative")
    _check_policy_safety(production_instruction)

    # Enforce promotion gates even on direct insert
    if evidence_level == "L3_CONTROLLED_TEST":
        if sample_size < 2 or confidence < 0.65 or not (reviewer and reviewer.strip()):
            raise ValueError("L3_CONTROLLED_TEST requires sample_size>=2, confidence>=0.65, and reviewer attestation")
    if evidence_level == "L4_REPLICATED_FINDING":
        if sample_size < 4 or confidence < 0.80 or not (reviewer and reviewer.strip()):
            raise ValueError("L4_REPLICATED_FINDING requires sample_size>=4, confidence>=0.80, and reviewer attestation")
        if contradicting_evidence.strip() and "unresolved" in contradicting_evidence.lower():
            raise ValueError("Cannot promote to L4_REPLICATED_FINDING with unresolved contradicting evidence")

    existing = store.query("SELECT version FROM learning_memory WHERE learning_id = ?", (learning_id,))
    version = (existing[0]["version"] + 1) if existing else 1
    ts = int(time.time())

    store.execute(
        """INSERT OR REPLACE INTO learning_memory
        (learning_id, category, version, evidence_level, applicable_formats, sample_size, confidence,
         supporting_evidence, contradicting_evidence, production_instruction, reviewer, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (learning_id, category, version, evidence_level, applicable_formats, sample_size, confidence,
         supporting_evidence, contradicting_evidence, production_instruction, reviewer, ts),
    )
    return store.query("SELECT * FROM learning_memory WHERE learning_id = ?", (learning_id,))[0]


def promote_learning(
    store: RetentionStore,
    learning_id: str,
    target_level: str,
    new_sample_size: int,
    new_confidence: float,
    reviewer: str,
) -> dict[str, Any]:
    rows = store.query("SELECT * FROM learning_memory WHERE learning_id = ?", (learning_id,))
    if not rows:
        raise ValueError(f"Unknown learning_id: {learning_id}")
    cur = rows[0]
    return record_learning(
        store=store,
        learning_id=learning_id,
        category=cur["category"],
        evidence_level=target_level,
        applicable_formats=cur["applicable_formats"],
        sample_size=new_sample_size,
        confidence=new_confidence,
        supporting_evidence=cur["supporting_evidence"],
        contradicting_evidence=cur["contradicting_evidence"],
        production_instruction=cur["production_instruction"],
        reviewer=reviewer,
    )


def get_active_learnings(store: RetentionStore, fmt: str | None = None) -> list[dict[str, Any]]:
    rows = store.query("SELECT * FROM learning_memory ORDER BY confidence DESC, sample_size DESC")
    if fmt:
        return [r for r in rows if fmt in r["applicable_formats"] or "all" in r["applicable_formats"]]
    return rows
