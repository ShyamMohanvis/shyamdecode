"""Semantic Script Analyzer for Shyam Decode (Template-Free).

Analyzes an approved narration script to extract semantic intent, physical/software
subjects, metrics, and timing without forcing fixed archetypes or templates.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any

from .technique_library import retrieve_techniques


def extract_numbers_and_entities(text: str) -> dict[str, Any]:
    """Extract real numbers, units, and CTA keywords directly from narration."""
    nums = re.findall(r"\d+(?:[.,]\d+)?\s*(?:%|KB|MB|GB|bytes|B|ms|s|x)?", text, flags=re.I)
    nums = [n.strip() for n in nums if n.strip()]
    kw_match = re.search(r"(?i:comment(?:\s+karo)?)\s+([A-Z0-9]{3,})", text)
    return {
        "metrics": nums[:3],
        "cta_keyword": kw_match.group(1) if kw_match else None,
        "has_question": "?" in text or any(w in text.lower() for w in ("kya", "kyu", "kaise")),
    }


def classify_beat_intent(text: str, index: int, total: int) -> str:
    """Infer the semantic communication intent of a narration chunk."""
    t = text.lower()
    if index == 0:
        if any(w in t for w in ("ms", "seconds", "faster", "90%", "kb", "bytes")) and "?" not in t:
            return "surprising_result"
        if "?" in t or any(w in t for w in ("kya", "kyu", "kaise", "why", "how")):
            return "question"
        if any(w in t for w in ("break", "toot", "nightmare", "slow", "waste", "fail", "galat")):
            return "problem"
        return "surprising_result"
    if index == total - 1 or any(w in t for w in ("comment", "follow", "dm", "link")):
        return "cta"
    if any(w in t for w in ("warning", "catch", "limit", "nahi", "empty", "gpu", "ocr", "trap", "error")):
        return "warning"
    if any(w in t for w in ("faster", "speed", "ms", "seconds", "99.", "kb", "bytes", "150x", "%")):
        return "speed_improvement"
    if any(re.search(rf"\b{w}\b", t) for w in ("click", "ui", "button", "toggle", "screen", "app", "dashboard", "profiler")):
        return "software_tutorial"
    if any(re.search(rf"\b{w}\b", t) for w in ("cli", "command", "init", "install", "pip", "npm", "run", "render", "python", "ffmpeg")):
        return "cli_execution"
    if any(w in t for w in ("step", "pehle", "phir", "loop", "inspect", "pipeline", "workflow", "auto", "bridge")):
        return "workflow"
    if any(w in t for w in ("vs", "pehle", "ab ", "better", "replace", "compare", "instead")):
        return "comparison"
    if any(w in t for w in ("rag", "mcp", "scale", "production", "agents", "clean ho")):
        return "payoff"
    return "solution"


def direct_script(
    episode_id: str,
    chunks: list[dict[str, Any]],
    previous_blueprints: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Produce a semantic breakdown & optional technique references (no forced templates)."""
    total = len(chunks)
    beats: list[dict[str, Any]] = []
    for i, chunk in enumerate(chunks):
        intent = classify_beat_intent(chunk["text"], i, total)
        entities = extract_numbers_and_entities(chunk["text"])
        refs = retrieve_techniques(intent, limit=2)
        beats.append({
            "beat_index": i,
            "chunk_id": chunk.get("id", f"beat_{i+1:02d}"),
            "start_s": float(chunk.get("start", 0.0)),
            "end_s": float(chunk.get("end", 0.0)),
            "narration": chunk["text"],
            "semantic_intent": intent,
            "entities": entities,
            "reference_techniques": [r["id"] for r in refs],
        })

    return {
        "schema": "sd_semantic_plan/3.0",
        "episode_id": episode_id,
        "brand_style": "SHYAM_HYBRID_NAVY_KALLAWAY",
        "script_sha256": hashlib.sha256(
            "\n".join(c["text"] for c in chunks).encode("utf-8")
        ).hexdigest()[:16],
        "beats": beats,
    }


def evaluate_variation(blueprint: dict[str, Any], previous_blueprints: list[dict[str, Any]]) -> dict[str, Any]:
    """Retained only as an optional diagnostic; never drives visual selection."""
    return {"status": "CUSTOM_AUTHORED", "note": "Each episode authors bespoke visuals from script meaning."}


def compute_dhash(image_path: str, hash_size: int = 8) -> str:
    """Compute a pure-PIL/NumPy 64-bit difference hash (dHash) as supplementary diagnostic."""
    from PIL import Image
    import numpy as np

    img = Image.open(image_path).convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    arr = np.asarray(img, dtype=np.int16)
    diff = arr[:, 1:] > arr[:, :-1]
    bits = "".join("1" if b else "0" for b in diff.flatten())
    return f"{int(bits, 2):0{hash_size * hash_size // 4}x}"
