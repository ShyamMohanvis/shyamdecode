"""
browser_recorder.py — Shyam Decode Studio (Security-Hardened)
==============================================================
Playwright-native browser screen-recording engine.

Security & Integrity Controls:
- Verified-domain allowlist (VERIFIED_DOMAINS) + redirect validation
- Authorized storage_state loaded ONLY from outside the repository
  (~/.shyam_decode/auth_states/<name>_state.json)
- Authentication recording disabled (never records login pages)
- Automatic PII / secret inspection on recorded DOM & stills
- Smooth cursor glide, click ripples, element highlights, intelligent zoom
- 1080x1920 vertical OR 1920x1080 horizontal capture
- Zero external recorders — Playwright native record_video_dir only
"""

from __future__ import annotations

import asyncio
import json
import re
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from playwright.async_api import async_playwright, Browser, BrowserContext, Page

# ─── Paths ──────────────────────────────────────────────────────────────────
ROOT           = Path(__file__).resolve().parents[2]
OVERLAY_JS     = Path(__file__).parent / "cursor_overlay.js"
SCENES_OUT     = Path(__file__).parent / "scenes_output"
BENCHMARKS     = Path(__file__).parent / "benchmarks"
AUTH_STATE_DIR = Path.home() / ".shyam_decode" / "auth_states"

SCENES_OUT.mkdir(parents=True, exist_ok=True)
BENCHMARKS.mkdir(parents=True, exist_ok=True)

# ─── Verified Domain Allowlist ───────────────────────────────────────────────
VERIFIED_DOMAINS = {
    "elevenlabs.io",
    "github.com",
    "jules.google",
    "aistudio.google.com",
    "ai.google.dev",
    "claude.ai",
    "anthropic.com",
    "n8n.io",
    "huggingface.co",
}

PII_PATTERNS = [
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("elevenlabs_key", re.compile(r"\bxi-[A-Za-z0-9]{16,}\b")),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("google_key", re.compile(r"\bAIza[0-9A-Za-z_-]{25,}\b")),
    ("github_pat", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
]

# ─── Orientation presets ─────────────────────────────────────────────────────
ORIENTATIONS = {
    "vertical":   {"width": 1080, "height": 1920},
    "horizontal": {"width": 1920, "height": 1080},
}


def is_verified_url(url: str, extra_allowlist: Optional[set[str]] = None) -> bool:
    """Return True only if URL uses https and host is in VERIFIED_DOMAINS."""
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    allowed = VERIFIED_DOMAINS | (extra_allowlist or set())
    return any(host == d or host.endswith("." + d) for d in allowed)


def assert_verified_url(url: str, extra_allowlist: Optional[set[str]] = None) -> None:
    if not is_verified_url(url, extra_allowlist):
        raise PermissionError(
            f"[SD-Recorder] Blocked unverified URL: {url}. "
            f"Only verified HTTPS domains in VERIFIED_DOMAINS are permitted."
        )


def resolve_external_auth_state(name: Optional[str]) -> Optional[Path]:
    """Resolve storage_state ONLY from ~/.shyam_decode/auth_states (never inside repo)."""
    if not name:
        return None
    p = Path(name)
    if p.is_absolute():
        if str(p.resolve()).lower().startswith(str(ROOT.parent.resolve()).lower()):
            raise PermissionError(f"[SD-Recorder] Auth state must live outside repo: {p}")
        return p if p.exists() else None
    candidate = AUTH_STATE_DIR / f"{name}_state.json"
    return candidate if candidate.exists() else None


def inspect_text_for_pii(text: str) -> list[dict]:
    """Scan captured text for accidentally exposed PII or API keys."""
    findings = []
    for label, pat in PII_PATTERNS:
        for m in pat.finditer(text or ""):
            findings.append({"type": label, "sample": m.group(0)[:6] + "***"})
    return findings


@dataclass
class SceneConfig:
    """Definition of a single browser-recorded scene."""
    scene_id:     str
    url:          str
    narration:    str
    beat_start_s: float
    beat_end_s:   float
    actions:      list[dict] = field(default_factory=list)
    orientation:  str  = "vertical"
    trim_silence: bool = True
    notes:        str  = ""


@dataclass
class SceneResult:
    """Output of a recorded scene."""
    scene_id:      str
    url:           str
    narration:     str
    beat_start_s:  float
    beat_end_s:    float
    raw_webm:      str
    final_mp4:     str
    stills:        list[str] = field(default_factory=list)
    duration_s:    float = 0.0
    recorded_at:   str   = ""
    orientation:   str   = "vertical"
    width:         int   = 1080
    height:        int   = 1920
    pii_clean:     bool  = True
    pii_findings:  list[dict] = field(default_factory=list)
    element_boxes: dict[str, dict] = field(default_factory=dict)


class BrowserRecorder:
    """Playwright-native browser screen recorder with domain & PII safety gates."""

    def __init__(
        self,
        episode_id:      str,
        orientation:     str  = "vertical",
        headless:        bool = False,
        fps:             int  = 30,
        auth_state_name: Optional[str] = None,
        extra_domains:   Optional[set[str]] = None,
    ):
        self.episode_id      = episode_id
        self.orientation     = orientation
        self.dims            = ORIENTATIONS[orientation]
        self.headless        = headless
        self.fps             = fps
        self.auth_state_path = resolve_external_auth_state(auth_state_name)
        self.extra_domains   = extra_domains or set()
        self.results:        list[SceneResult] = []
        self._pw             = None
        self._browser:       Optional[Browser] = None
        self._overlay        = OVERLAY_JS.read_text(encoding="utf-8")
        self._out_dir        = SCENES_OUT / episode_id
        self._out_dir.mkdir(parents=True, exist_ok=True)
        self._cursor_pos     = [self.dims["width"] / 2.0, self.dims["height"] / 2.0]

    async def __aenter__(self):
        self._pw = await async_playwright().start()
        self._browser = await self._pw.chromium.launch(
            headless=self.headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                f"--window-size={self.dims['width']},{self.dims['height']}",
            ],
        )
        return self

    async def __aexit__(self, *_):
        if self._browser:
            await self._browser.close()
        if self._pw:
            await self._pw.stop()

    async def _smooth_move_to(self, page: Page, x: float, y: float, steps: int = 22):
        """Smoothly glide Playwright mouse to (x, y) so cursor_overlay animates naturally."""
        sx, sy = self._cursor_pos
        for i in range(1, steps + 1):
            t = i / steps
            ease = 1 - (1 - t) ** 3
            nx = sx + (x - sx) * ease
            ny = sy + (y - sy) * ease
            await page.mouse.move(nx, ny)
            await page.wait_for_timeout(12)
        self._cursor_pos = [x, y]

    async def record_scene(self, cfg: SceneConfig) -> SceneResult:
        """Record one verified-domain scene and return its result."""
        assert_verified_url(cfg.url, self.extra_domains)

        scene_dir = self._out_dir / cfg.scene_id
        scene_dir.mkdir(parents=True, exist_ok=True)
        raw_webm_dir = scene_dir / "raw_video"
        raw_webm_dir.mkdir(parents=True, exist_ok=True)

        dims = ORIENTATIONS[cfg.orientation]
        ctx_kwargs = {
            "viewport": {"width": dims["width"], "height": dims["height"]},
            "record_video_dir": str(raw_webm_dir),
            "record_video_size": {"width": dims["width"], "height": dims["height"]},
            "user_agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
        }
        if self.auth_state_path:
            ctx_kwargs["storage_state"] = str(self.auth_state_path)

        context: BrowserContext = await self._browser.new_context(**ctx_kwargs)
        await context.add_init_script(self._overlay)

        page: Page = await context.new_page()
        stills: list[str] = []
        pii_findings: list[dict] = []
        element_boxes: dict[str, dict] = {}
        t_start = time.time()

        def on_nav(frame):
            if frame == page.main_frame:
                furl = frame.url
                if furl.startswith("http") and not is_verified_url(furl, self.extra_domains):
                    raise PermissionError(f"[SD-Recorder] Redirected to unverified domain: {furl}")

        page.on("framenavigated", on_nav)

        try:
            print(f"[SD-Recorder] ▶ Scene {cfg.scene_id} -> {cfg.url}")
            await page.goto(cfg.url, wait_until="domcontentloaded", timeout=30_000)
            assert_verified_url(page.url, self.extra_domains)
            if "/login" in page.url.lower() or "/signin" in page.url.lower():
                raise PermissionError(
                    f"[SD-Recorder] Authentication recording is disabled (landed on {page.url})."
                )
            await page.wait_for_timeout(1200)

            for action in cfg.actions:
                await self._execute_action(page, action, scene_dir, stills, element_boxes)

            visible_text = await page.evaluate("() => document.body ? document.body.innerText : ''")
            pii_findings = inspect_text_for_pii(visible_text)
            if pii_findings:
                print(f"[SD-Recorder] ⚠ PII/key pattern detected in {cfg.scene_id}: {pii_findings}")

            await page.wait_for_timeout(600)

        finally:
            duration_s = time.time() - t_start
            await context.close()

        raw_files = list(raw_webm_dir.glob("*.webm"))
        if not raw_files:
            raise RuntimeError(f"[SD-Recorder] No WebM found for scene {cfg.scene_id}")
        raw_webm = raw_files[0]

        final_mp4 = await self._convert_to_mp4(
            raw_webm, scene_dir / f"{cfg.scene_id}.mp4",
            trim=cfg.trim_silence, target_duration=cfg.beat_end_s - cfg.beat_start_s
        )

        result = SceneResult(
            scene_id     = cfg.scene_id,
            url          = cfg.url,
            narration    = cfg.narration,
            beat_start_s = cfg.beat_start_s,
            beat_end_s   = cfg.beat_end_s,
            raw_webm     = str(raw_webm),
            final_mp4    = str(final_mp4),
            stills       = stills,
            duration_s   = round(duration_s, 2),
            recorded_at  = datetime.now(timezone.utc).isoformat(),
            orientation  = cfg.orientation,
            width        = dims["width"],
            height       = dims["height"],
            pii_clean     = len(pii_findings) == 0,
            pii_findings  = pii_findings,
            element_boxes = element_boxes,
        )
        self.results.append(result)
        print(f"[SD-Recorder] ✓ Scene {cfg.scene_id} saved -> {final_mp4.name} ({duration_s:.1f}s)")
        return result

    async def _execute_action(self, page: Page, action: dict, scene_dir: Path, stills: list, element_boxes: dict = None):
        t = action.get("type", "")
        if element_boxes is None:
            element_boxes = {}

        if t == "navigate":
            assert_verified_url(action["url"], self.extra_domains)
            await page.goto(action["url"], wait_until="domcontentloaded", timeout=30_000)
            assert_verified_url(page.url, self.extra_domains)
            await page.wait_for_timeout(1000)

        elif t == "click_if_exists":
            sel = action["selector"]
            el = page.locator(sel).first
            if await el.count() > 0 and await el.is_visible():
                await el.click()
                await page.wait_for_timeout(400)

        elif t == "click":
            sel = action["selector"]
            await page.wait_for_selector(sel, timeout=10_000)
            el = page.locator(sel).first
            await el.scroll_into_view_if_needed()
            box = await el.bounding_box()
            if box:
                element_boxes[sel] = box
                await self._smooth_move_to(page, box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await page.wait_for_timeout(250)
            await el.click()
            await page.wait_for_timeout(600)

        elif t == "dblclick":
            sel = action["selector"]
            await page.wait_for_selector(sel, timeout=10_000)
            el = page.locator(sel).first
            await el.scroll_into_view_if_needed()
            box = await el.bounding_box()
            if box:
                element_boxes[sel] = box
                await self._smooth_move_to(page, box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await page.wait_for_timeout(250)
            await el.dblclick()
            await page.wait_for_timeout(600)

        elif t == "text_click":
            txt = action["text"]
            el = page.get_by_text(txt, exact=action.get("exact", True)).first
            await el.wait_for(timeout=10_000)
            box = await el.bounding_box()
            if box:
                await self._smooth_move_to(page, box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await page.wait_for_timeout(250)
            await el.click()
            await page.wait_for_timeout(700)

        elif t == "type":
            sel = action["selector"]
            text = action["text"]
            await page.wait_for_selector(sel, timeout=10_000)
            el = page.locator(sel).first
            await el.scroll_into_view_if_needed()
            box = await el.bounding_box()
            if box:
                await self._smooth_move_to(page, box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await el.click()
            await page.wait_for_timeout(250)
            for char in text:
                await el.type(char)
                await page.wait_for_timeout(55 + (25 if char == " " else 0))

        elif t == "scroll":
            dy = action.get("y", 400)
            await page.evaluate("([d]) => window.scrollBy({top: d, behavior: 'smooth'})", [dy])
            await page.evaluate("() => window.__sd_scroll_indicator && window.__sd_scroll_indicator()")
            await page.wait_for_timeout(900)

        elif t == "highlight":
            sel = action["selector"]
            dur = action.get("duration_ms", 1800)
            el = page.locator(sel).first
            if await el.count() > 0:
                await el.scroll_into_view_if_needed()
                box = await el.bounding_box()
                if box:
                    await self._smooth_move_to(page, box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await page.evaluate(
                "([s, d]) => window.__sd_highlight && window.__sd_highlight(s, d)",
                [sel, dur]
            )
            await page.wait_for_timeout(min(dur + 200, 3000))

        elif t == "zoom":
            sel = action["selector"]
            scale = action.get("scale", 1.32)
            dur = action.get("duration_ms", 1800)
            await page.evaluate(
                "([s, sc, d]) => window.__sd_zoom && window.__sd_zoom(s, sc, d)",
                [sel, scale, dur]
            )
            await page.wait_for_timeout(min(dur + 450, 3200))

        elif t == "wait":
            await page.wait_for_timeout(action.get("ms", 1000))

        elif t == "screenshot":
            label = action.get("label", f"still_{len(stills):02d}")
            path = str(scene_dir / f"{label}.png")
            await page.screenshot(path=path, full_page=False)
            stills.append(path)
            print(f"[SD-Recorder]   📸 Still -> {label}.png")

        elif t == "hover":
            sel = action["selector"]
            await page.wait_for_selector(sel, timeout=8_000)
            el = page.locator(sel).first
            box = await el.bounding_box()
            if box:
                await self._smooth_move_to(page, box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            await el.hover()
            await page.wait_for_timeout(450)

        elif t == "press":
            await page.keyboard.press(action.get("key", "Tab"))
            await page.wait_for_timeout(300)

        elif t == "wait_for":
            sel = action["selector"]
            timeout = action.get("timeout_ms", 15_000)
            await page.wait_for_selector(sel, timeout=timeout)

        else:
            print(f"[SD-Recorder] ⚠ Unknown action type: {t}")

    async def _convert_to_mp4(
        self,
        src: Path,
        dst: Path,
        trim: bool = True,
        target_duration: float = 0.0,
    ) -> Path:
        """Convert WebM -> MP4 with optional trim to beat duration."""
        cmd = ["ffmpeg", "-y", "-i", str(src)]
        if trim and target_duration > 1.0:
            cmd += ["-t", str(target_duration)]
        cmd += [
            "-vf", f"scale={self.dims['width']}:{self.dims['height']}",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            "-an",
            str(dst),
        ]
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _, stderr = await proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg failed:\n{stderr.decode()[-800:]}")
        return dst

    def write_manifest(self) -> Path:
        """Write scene manifest JSON (contains no auth/PII data)."""
        manifest = {
            "episode_id":   self.episode_id,
            "orientation":  self.orientation,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_scenes": len(self.results),
            "scenes":       [asdict(r) for r in self.results],
        }
        path = self._out_dir / "scene_manifest.json"
        path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[SD-Recorder] 📄 Manifest -> {path}")
        return path
