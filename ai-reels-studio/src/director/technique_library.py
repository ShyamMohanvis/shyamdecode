"""Selective retriever for Shyam Decode's compact animation technique library."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

LIBRARY_PATH = Path(__file__).resolve().parents[3] / "brand" / "shyam_decode_editorial_v2" / "animation_techniques.json"


@lru_cache(maxsize=1)
def load_library(path: Path = LIBRARY_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def retrieve_techniques(
    semantic_intent: str,
    avoid_ids: set[str] | None = None,
    limit: int = 2,
) -> list[dict[str, Any]]:
    """Return only the top matching techniques for a beat's semantic intent."""
    avoid = avoid_ids or set()
    intent = semantic_intent.lower().strip()
    scored: list[tuple[int, dict[str, Any]]] = []
    for tech in load_library()["techniques"]:
        if tech["id"] in avoid:
            continue
        contexts = [c.lower() for c in tech.get("suitable_contexts", [])]
        score = 0
        if intent in contexts:
            score += 5
        for c in contexts:
            if c in intent or intent in c:
                score += 2
        if score > 0:
            scored.append((score, tech))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [t for _, t in scored[:limit]]
