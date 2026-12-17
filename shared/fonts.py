"""Cross-platform font and root-path resolution for Windows and Linux cloud agents."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Iterable

from PIL import ImageFont

REPO_ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent))

_FONT_CANDIDATES: dict[str, list[str]] = {
    "black": [
        "Inter-Black.ttf",
        "ariblk.ttf",
        "DejaVuSans-Bold.ttf",
        "LiberationSans-Bold.ttf",
        "NotoSans-Black.ttf",
        "arialbd.ttf",
    ],
    "sans_bold": [
        "Inter-Bold.ttf",
        "segoeuib.ttf",
        "arialbd.ttf",
        "DejaVuSans-Bold.ttf",
        "LiberationSans-Bold.ttf",
        "NotoSans-Bold.ttf",
    ],
    "sans": [
        "Inter-Regular.ttf",
        "segoeui.ttf",
        "arial.ttf",
        "DejaVuSans.ttf",
        "LiberationSans-Regular.ttf",
        "NotoSans-Regular.ttf",
    ],
    "mono_bold": [
        "JetBrainsMono-Bold.ttf",
        "consolab.ttf",
        "DejaVuSansMono-Bold.ttf",
        "LiberationMono-Bold.ttf",
    ],
    "mono": [
        "JetBrainsMono-Regular.ttf",
        "consola.ttf",
        "DejaVuSansMono.ttf",
        "LiberationMono-Regular.ttf",
    ],
    "serif_italic": [
        "georgiai.ttf",
        "DejaVuSerif-Italic.ttf",
        "LiberationSerif-Italic.ttf",
        "Georgia-Italic.ttf",
    ],
}


def _search_dirs() -> list[Path]:
    dirs: list[Path] = []
    env_dir = os.environ.get("SHYAM_FONT_DIR")
    if env_dir:
        dirs.append(Path(env_dir))
    dirs.append(REPO_ROOT / "assets" / "fonts")
    dirs.extend(
        [
            Path("C:/Windows/Fonts"),
            Path("/usr/share/fonts/truetype/inter"),
            Path("/usr/share/fonts/truetype/dejavu"),
            Path("/usr/share/fonts/truetype/liberation"),
            Path("/usr/share/fonts/truetype/noto"),
            Path("/usr/share/fonts/truetype"),
            Path("/usr/share/fonts"),
            Path("/System/Library/Fonts"),
            Path("/Library/Fonts"),
        ]
    )
    return dirs


def resolve_font_path(role: str = "sans_bold", extra_candidates: Iterable[str] = ()) -> str | None:
    """Return the first existing font path for the given semantic role, or None."""
    candidates = list(extra_candidates) + _FONT_CANDIDATES.get(role, _FONT_CANDIDATES["sans_bold"])
    search_dirs = _search_dirs()
    for name in candidates:
        p = Path(name)
        if p.is_file():
            return str(p)
        for d in search_dirs:
            candidate = d / name
            if candidate.is_file():
                return str(candidate)
    return None


@lru_cache(maxsize=128)
def load_font(role: str = "sans_bold", size: int = 32, extra_candidates: tuple[str, ...] = ()) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a PIL TrueType font cross-platform with graceful default fallback."""
    size = max(8, int(size))
    path = resolve_font_path(role, extra_candidates)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()
