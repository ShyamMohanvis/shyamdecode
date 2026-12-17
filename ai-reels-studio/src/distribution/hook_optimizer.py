"""Hook Optimization Engine for Shyam Decode Reels and Shorts.

Generates and evaluates 6 archetypal hooks for unlocked scripts,
and provides on-screen visual presentation optimization for locked scripts.
"""
from typing import Any, Dict, List, Optional

HOOK_ARCHETYPES = {
    "VISIBLE_RESULT_FIRST": "Lead with the finished code or running UI in the first 1.5 seconds.",
    "UNEXPECTED_COMPARISON": "Contrast two familiar tools or workflows in a surprising, educational way.",
    "COMMON_EXPENSIVE_MISTAKE": "Highlight a common architectural flaw, token waste, or setup pitfall.",
    "TIME_SAVING_DEMO": "Demonstrate automating a tedious 2-hour developer chore in 15 seconds.",
    "SURPRISING_TECHNICAL_FACT": "Reveal an under-the-hood implementation detail (parameters, routing, cache).",
    "PRACTICAL_DEVELOPER_SHORTCUT": "Provide an immediately actionable code snippet, terminal command, or repo setup.",
}

HOOK_EVALUATION_CRITERIA = (
    "first_2s_clarity",
    "specificity",
    "credibility",
    "curiosity",
    "visual_demonstrability",
    "natural_hinglish",
    "content_alignment",
)


class HookCandidate:
    """An individual hook option with qualitative rubrics."""

    def __init__(
        self,
        archetype: str,
        spoken_hook_hinglish: str,
        on_screen_headline_english: str,
        first_frame_visual: str,
        scores: Dict[str, str],  # criterion -> "HIGH" | "MEDIUM" | "LOW"
        rationale: str,
    ):
        if archetype not in HOOK_ARCHETYPES:
            raise ValueError(f"Unknown archetype: {archetype}")
        self.archetype = archetype
        self.spoken_hook_hinglish = spoken_hook_hinglish
        self.on_screen_headline_english = on_screen_headline_english
        self.first_frame_visual = first_frame_visual
        self.scores = scores
        self.rationale = rationale

    def to_dict(self) -> Dict[str, Any]:
        return {
            "archetype": self.archetype,
            "spoken_hook_hinglish": self.spoken_hook_hinglish,
            "on_screen_headline_english": self.on_screen_headline_english,
            "first_frame_visual": self.first_frame_visual,
            "scores": self.scores,
            "rationale": self.rationale,
        }


class HookOptimizer:
    """Evaluates hook options for unlocked scripts and visual enhancements for locked scripts."""

    SCORE_MAP = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}

    def evaluate_candidates(self, candidates: List[HookCandidate]) -> Dict[str, Any]:
        """Rank hook candidates based on qualitative criteria."""
        evaluated = []
        for c in candidates:
            total = sum(self.SCORE_MAP.get(c.scores.get(k, "LOW"), 1) for k in HOOK_EVALUATION_CRITERIA)
            evaluated.append({"candidate": c.to_dict(), "total_score": total})

        evaluated.sort(key=lambda x: x["total_score"], reverse=True)
        recommended = evaluated[0] if evaluated else None
        return {
            "evaluated_count": len(evaluated),
            "ranked": evaluated,
            "recommended": recommended,
            "editorial_rule": "A hook must never promise an outcome that the Reel's technical scenes cannot demonstrate.",
        }

    def optimize_locked_presentation(
        self,
        locked_narration_sample: str,
        first_frame_artwork_concept: str,
        editorial_headline_lines: List[str],
        timing_adjustments: Dict[str, Any],
        caption_emphasis_words: List[str],
        cover_headline: str,
    ) -> Dict[str, Any]:
        """Optimize the visual and typographical framing of a locked script without altering spoken words."""
        return {
            "status": "LOCKED_SCRIPT_VISUAL_OPTIMIZATION",
            "spoken_audio_preservation": "STRICTLY_UNTOUCHED",
            "locked_narration_sample": locked_narration_sample,
            "first_frame_artwork": first_frame_artwork_concept,
            "editorial_headline": {
                "lines": editorial_headline_lines,
                "role": "headline",
                "max_width_px": 532,
            },
            "timing_adjustments": timing_adjustments,
            "caption_styling": {
                "emphasis_words": caption_emphasis_words,
                "color_role": "highlight",
                "phone_safe_check_at_360px": True,
            },
            "cover_concept": {
                "headline": cover_headline,
                "branding": "Shyam Decode",
                "handle": "@shyam.decode",
            },
        }
