"""Feature-flag, brand token, and path configuration for Editorial Motion V4."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent))
CONFIG_PATH = ROOT / "config" / "editorial_v4.json"
BRAND_TOKENS_PATH = ROOT / "brand" / "shyam_decode_editorial_v2" / "brand_tokens.json"
MOTION_TOKENS_PATH = ROOT / "brand" / "shyam_decode_editorial_v2" / "motion_tokens.json"
MM_DIR = ROOT / ".agents" / "skills" / "motionmaxxing"
SFX_ROOT = ROOT / "decode-kits" / "products" / "sfx-pack" / "sfx"
DEFAULT_SCORE_WAV = ROOT / "outputs" / "reels" / "youtube-agent" / "final" / "score.wav"


def load_v4_config() -> dict[str, Any]:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    env_val = os.environ.get(cfg.get("feature_flag", "SHYAM_EDITORIAL_V4_EXPERIMENTAL"))
    if env_val is not None:
        cfg["experimental_enabled"] = env_val.strip().lower() in ("1", "true", "yes", "on")
    return cfg


def require_experimental_enabled(brand_id: str = "shyam-decode") -> dict[str, Any]:
    cfg = load_v4_config()
    if brand_id.lower() != "shyam-decode":
        raise RuntimeError(
            f"Brand isolation violation: Editorial V4 strictly serves Shyam Decode only (got {brand_id!r})."
        )
    if not cfg.get("experimental_enabled", False):
        raise RuntimeError(
            f"Feature flag {cfg.get('feature_flag')} is disabled. Enable it in config/editorial_v4.json or environment."
        )
    return cfg
