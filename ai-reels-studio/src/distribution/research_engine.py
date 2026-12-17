"""Multi-Stream Research Engine and Topic Opportunity Engine for Shyam Decode.

Combines three independent research streams:
1. Search Intelligence (OpenSEO Adapter / Web Search Intent)
2. Social Content Reference Research (Verified Instagram/YouTube metadata)
3. Official Technical Fact Verification (Primary source documentation ledger)
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .openseo_adapter import (
    OpenSEOResearchAdapter,
    SOURCE_GOOGLE_SEARCH,
    SOURCE_INSTAGRAM_REFERENCE,
    SOURCE_OFFICIAL_PRODUCT_SOURCE,
    SOURCE_OPENSEO_DATAFORSEO,
    SOURCE_YOUTUBE_REFERENCE,
)


class SocialReferenceEntry:
    """Structured representation of verifiable social reference content."""

    def __init__(
        self,
        platform: str,
        url: str,
        published_date: str,
        topic: str,
        first_frame_concept: str,
        first_spoken_hook: str,
        runtime_seconds: float,
        visual_technique: str,
        demonstrated_benefit: str,
        cta: str,
        public_views: Optional[int] = None,
        public_likes: Optional[int] = None,
        inspected_directly: bool = True,
        notes: str = "",
    ):
        self.platform = platform
        self.url = url
        self.published_date = published_date
        self.topic = topic
        self.first_frame_concept = first_frame_concept
        self.first_spoken_hook = first_spoken_hook
        self.runtime_seconds = runtime_seconds
        self.visual_technique = visual_technique
        self.demonstrated_benefit = demonstrated_benefit
        self.cta = cta
        self.public_views = public_views
        self.public_likes = public_likes
        self.inspected_directly = inspected_directly
        self.notes = notes

    def to_dict(self) -> Dict[str, Any]:
        return {
            "platform": self.platform,
            "url": self.url,
            "published_date": self.published_date,
            "topic": self.topic,
            "first_frame_concept": self.first_frame_concept,
            "first_spoken_hook": self.first_spoken_hook,
            "runtime_seconds": self.runtime_seconds,
            "visual_technique": self.visual_technique,
            "demonstrated_benefit": self.demonstrated_benefit,
            "cta": self.cta,
            "public_views": self.public_views if self.public_views is not None else "UNMEASURED",
            "public_likes": self.public_likes if self.public_likes is not None else "UNMEASURED",
            "inspected_directly": self.inspected_directly,
            "notes": self.notes,
        }


class TechnicalFactVerification:
    """Verified ledger entry for technical product claims."""

    def __init__(
        self,
        product_name: str,
        version: str,
        primary_source_url: str,
        features_verified: List[str],
        license_type: str,
        access_pricing: str,
        hardware_requirements: str,
        technical_limitations: str,
        verification_date: str,
    ):
        self.product_name = product_name
        self.version = version
        self.primary_source_url = primary_source_url
        self.features_verified = features_verified
        self.license_type = license_type
        self.access_pricing = access_pricing
        self.hardware_requirements = hardware_requirements
        self.technical_limitations = technical_limitations
        self.verification_date = verification_date

    def to_dict(self) -> Dict[str, Any]:
        return {
            "product_name": self.product_name,
            "version": self.version,
            "primary_source_url": self.primary_source_url,
            "features_verified": self.features_verified,
            "license_type": self.license_type,
            "access_pricing": self.access_pricing,
            "hardware_requirements": self.hardware_requirements,
            "technical_limitations": self.technical_limitations,
            "verification_date": self.verification_date,
        }


class TopicOpportunityEngine:
    """Evaluates candidate topics across 9 qualitative dimensions."""

    CRITERIA = (
        "audience_relevance",
        "search_intent",
        "timeliness",
        "practical_usefulness",
        "visual_demonstration",
        "shareability",
        "evidence_strength",
        "production_feasibility",
        "follow_up_resource",
    )

    WEIGHTS = {
        "audience_relevance": 1.2,
        "search_intent": 1.0,
        "timeliness": 1.1,
        "practical_usefulness": 1.2,
        "visual_demonstration": 1.3,
        "shareability": 1.2,
        "evidence_strength": 1.1,
        "production_feasibility": 1.0,
        "follow_up_resource": 1.0,
    }

    SCORE_MAP = {"HIGH": 3.0, "MEDIUM": 2.0, "LOW": 1.0}

    def __init__(self, openseo_adapter: Optional[OpenSEOResearchAdapter] = None):
        self.adapter = openseo_adapter or OpenSEOResearchAdapter()

    def evaluate_candidate(
        self,
        topic_id: str,
        title: str,
        summary: str,
        ratings: Dict[str, str],  # criterion -> "HIGH" | "MEDIUM" | "LOW"
        rationale: Dict[str, str],
        resource_concept: str,
    ) -> Dict[str, Any]:
        """Score an individual candidate qualitatively and calculate weighted rank score."""
        for c in self.CRITERIA:
            if c not in ratings:
                raise ValueError(f"Missing rating for criterion: {c}")

        weighted_score = sum(
            self.SCORE_MAP.get(ratings[c].upper(), 1.0) * self.WEIGHTS[c]
            for c in self.CRITERIA
        )

        return {
            "topic_id": topic_id,
            "title": title,
            "summary": summary,
            "ratings": ratings,
            "rationale": rationale,
            "weighted_score": round(weighted_score, 2),
            "resource_concept": resource_concept,
        }

    def rank_candidates(self, candidates: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Rank candidates and return top 3 with qualitative decision."""
        sorted_candidates = sorted(candidates, key=lambda x: x["weighted_score"], reverse=True)
        top_3 = sorted_candidates[:3]
        recommended = top_3[0] if top_3 else None

        return {
            "evaluated_count": len(candidates),
            "top_3": top_3,
            "recommended": recommended,
            "operating_principle": "Rankings reflect qualitative feasibility and educational impact, not universal virality guarantees.",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
