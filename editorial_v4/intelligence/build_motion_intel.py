"""Build the Editorial Motion V4 SQLite FTS5 Motion Intelligence Library.

Ingests:
  1. awesome-opus5-5-videos/data/videos.json (703 entries, MIT)
  2. opus-video-prompts/cases.json (54 cases, attribution-required)
  3. opus-video-prompts/prompts/*.md (18 curated prompts, attribution-required)
  4. .agents/skills/motionmaxxing/library/moments.jsonl (716 entries, Apache-2.0)

Translates relevant Chinese/CJK descriptions offline via domain glossary,
deduplicates overlapping URLs/cases, classifies across the 9 core motion
domains, flags incomplete/external-asset entries, extracts original reusable
design principles, and builds an FTS5 searchable SQLite index.
"""

from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[2]))
AWESOME_JSON = ROOT / "research" / "motion_intelligence_sources" / "awesome-opus5-5-videos" / "data" / "videos.json"
OPUS_CASES_JSON = ROOT / "research" / "motion_intelligence_sources" / "opus-video-prompts" / "cases.json"
OPUS_PROMPTS_DIR = ROOT / "research" / "motion_intelligence_sources" / "opus-video-prompts" / "prompts"
MOTIONMAXXING_JSONL = ROOT / ".agents" / "skills" / "motionmaxxing" / "library" / "moments.jsonl"

OUT_DIR = ROOT / "editorial_v4" / "intelligence"
DB_PATH = OUT_DIR / "motion_intel.sqlite"
REPORT_PATH = OUT_DIR / "INTELLIGENCE_REPORT.md"

DOMAINS = (
    "hooks",
    "product_demos",
    "coding_tutorials",
    "ai_workflows",
    "animated_typography",
    "transitions",
    "camera_choreography",
    "procedural_3d",
    "sound_sync",
)

# Comprehensive offline glossary for translating CJK (Chinese/Japanese) motion terms
# without any external or paid API.
CJK_GLOSSARY: list[tuple[str, str]] = [
    ("产品广告", "product advertisement"),
    ("动态图形", "motion graphics"),
    ("科普讲解", "educational explainer"),
    ("叙事动画", "narrative animation"),
    ("艺术/3D", "3D and generative art"),
    ("音乐 MV", "music video"),
    ("B 站合集", "video showcase collection"),
    ("纪录/剪辑", "documentary and montage"),
    ("推理创业公司发布视频", "inference startup launch film"),
    ("网站改版汇成预告片", "website redesign compilation trailer"),
    ("可继续编辑的", "editable project"),
    ("旁白驱动的", "voiceover-driven"),
    ("动态设计师的高级审美", "senior motion designer aesthetic"),
    ("一句话即可出片", "one-shot concise prompt"),
    ("带结构的讲解与营销片模板", "structured explainer and marketing template"),
    ("产品宣传片", "product promo film"),
    ("像素/三维场景规格型提示词", "pixel and 3D specification prompt"),
    ("交互式相机镜头实验室", "interactive camera lens lab"),
    ("研究论文动画讲解", "research paper animated explainer"),
    ("AI 发展史", "history of AI timeline"),
    ("中华五千年历史速览", "5000-year historical timeline overview"),
    ("大气环流讲解", "atmospheric circulation scientific explainer"),
    ("物理竞赛压轴题讲解", "physics competition problem visualizer"),
    ("鸡尾酒配方动态图解", "layered ingredient measurement infographic"),
    ("特殊相对论", "special relativity spacetime visualizer"),
    ("真人口播改成线稿动画讲解", "talking-head pip with synchronized line-art B-roll"),
    ("奥斯特里茨战役历史电影", "procedural WebGL tactical battlefield cinema"),
    ("无缝 UI 形态变换循环", "seamless UI morphing loop with directional blur"),
    ("像素巫师施法动画", "integer-snapped procedural pixel art state machine"),
    ("从房间一路放大到夸克", "multi-scale continuous camera zoom traversal"),
    ("史前岛屿", "procedural Three.js volumetric terrain flythrough"),
    ("赛博/粒子", "particles and shaders"),
    ("线稿", "clean line-art vector drawing"),
    ("动态模糊", "motion blur / shutter accumulation"),
    ("镜头推进", "camera push-in zoom"),
    ("运镜", "camera choreography"),
    ("分镜", "storyboard planning"),
    ("转场", "scene transition"),
    ("旁白", "voiceover narration"),
    ("字幕", "timed captions"),
    ("音效", "synthesized sound effects"),
    ("配乐", "background score"),
    ("音乐", "music timing"),
    ("录屏", "screen recording capture"),
    ("渲染", "frame rendering"),
    ("交互", "interactive controls"),
    ("工作流", "workflow architecture"),
    ("形态变换", "UI shape morphing"),
    ("步骤计数器", "step counter"),
    ("进度条", "progress bar"),
    ("参考图", "reference image input"),
    ("外部素材", "external visual assets"),
    ("无外部素材", "zero external assets"),
    ("代码画", "code-drawn procedural graphics"),
    ("程序渲染", "procedural code rendering"),
    ("三维", "3D geometry"),
    ("模型", "3D model / AI model"),
    ("教程", "step-by-step tutorial"),
    ("讲解", "educational explanation"),
    ("宣传片", "promotional showcase"),
    ("展示", "product showcase"),
    ("可视化", "data visualization"),
    ("粒子", "particle simulation"),
    ("波形", "waveform visualization"),
    ("代码", "source code display"),
    ("终端", "terminal command animation"),
    ("对比", "before-after comparison"),
]

DOMAIN_KEYWORDS: dict[str, tuple[str, ...]] = {
    "hooks": (
        "hook", "opening", "result-first", "first 3", "hero punch", "title slam",
        "pattern interrupt", "attention", "shock", "bold claim", "cold open", "tagline",
    ),
    "product_demos": (
        "saas", "app ", "product", "ui ", "interface", "browser", "dashboard",
        "launch", "promo", "landing", "feature", "card", "mockup", "promo",
        "desktop", "mobile", "screen", "brand", "pricing",
    ),
    "coding_tutorials": (
        "code", "terminal", "cli", "syntax", "editor", "diff", "git", "api",
        "json", "config", "typing", "command", "ide", "developer", "script",
        "algorithm", "sort", "binary", "data structure",
    ),
    "ai_workflows": (
        "agent", "workflow", "pipeline", "llm", "ai ", "neural", "transformer",
        "attention", "node", "graph", "diagram", "orchestrat", "inference",
        "token", "embedding", "rag", "mcp",
    ),
    "animated_typography": (
        "kinetic", "typography", "type ", "font", "word", "letter", "headline",
        "text reveal", "caption", "subtitle", "mask", "stagger", "character",
        "split-text", "variable font",
    ),
    "transitions": (
        "transition", "morph", "match cut", "wipe", "whip", "dissolve", "zoom",
        "portal", "iris", "shutter", "tmix", "motion blur", "seamless loop",
        "snap", "cut",
    ),
    "camera_choreography": (
        "camera", "pan", "orbit", "dolly", "tracking", "zoom", "parallax",
        "depth of field", "cinematic", "focus", "push-in", "crane", "follow",
        "viewport",
    ),
    "procedural_3d": (
        "threejs", "three.js", "webgl", "3d", "shader", "glsl", "mesh", "ribbon",
        "sphere", "cube", "particle", "geometry", "lighting", "shadow", "terrain",
        "isometric", "perspective", "raymarch",
    ),
    "sound_sync": (
        "audio", "sound", "sfx", "beat", "music", "rhythm", "voiceover", "tts",
        "narration", "waveform", "spectrum", "fft", "tempo", "bpm", "sync",
    ),
}

EXTERNAL_ASSET_PATTERNS = re.compile(
    r"\b(ai-image|seedance|runway|kling|veo|sora|midjourney|flux|higgsfield|"
    r"after effects|premiere|blender|stock footage|attached photo|attached image|"
    r"reference image|uploaded image|img2vid|image-to-video|lip-sync|avatar|"
    r"elevenlabs|kokoro|mulmocast)\b",
    re.IGNORECASE,
)

ZH_EXTERNAL_PATTERNS = re.compile(
    r"(参考图|视频参考|油画|照片|角色图|外部素材|配音文件|实拍|blender|After Effects|AE)",
    re.IGNORECASE,
)


def canonicalize_url(url: str | None) -> str:
    if not url:
        return ""
    u = url.strip()
    u = re.sub(r"^https?://(www\.)?(twitter\.com)", "https://x.com", u, flags=re.I)
    u = re.sub(r"^https?://(www\.)?", "https://", u, flags=re.I)
    u = u.split("?")[0].rstrip("/")
    return u.lower()


def contains_cjk(text: str) -> bool:
    return bool(re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", text or ""))


def translate_cjk_terms(text: str) -> str:
    """Offline glossary + structural translation for CJK motion design descriptions."""
    if not text:
        return ""
    translated = text
    for src, dst in CJK_GLOSSARY:
        translated = translated.replace(src, f" {dst} ")
    # Collapse excess spaces while preserving readable context
    translated = re.sub(r"\s+", " ", translated).strip()
    return translated


def classify_domains(text: str, tech_tags: list[str], source_category: str = "") -> tuple[str, list[str]]:
    hay = f" {source_category} {' '.join(tech_tags)} {text} ".lower()
    scores: Counter[str] = Counter()
    for dom, kws in DOMAIN_KEYWORDS.items():
        for kw in kws:
            if kw in hay:
                scores[dom] += 2 if kw in (source_category.lower() + " " + " ".join(tech_tags).lower()) else 1
    if "threejs" in tech_tags or "webgl" in tech_tags or source_category == "3d":
        scores["procedural_3d"] += 3
    if "gsap" in tech_tags or "css" in tech_tags:
        scores["transitions"] += 1
        scores["animated_typography"] += 1
    if "audio" in tech_tags:
        scores["sound_sync"] += 3
    if "playable" in tech_tags or source_category in ("interactive", "产品广告"):
        scores["product_demos"] += 2
    if source_category in ("explainer", "科普讲解"):
        scores["ai_workflows"] += 1
        scores["camera_choreography"] += 1
    if "svg" in tech_tags:
        scores["ai_workflows"] += 1

    ranked = [d for d, _ in scores.most_common()]
    if not ranked:
        ranked = ["product_demos"]
    primary = ranked[0]
    secondary = [d for d in ranked[1:4] if scores[d] > 0]
    return primary, secondary


def extract_principles(
    title: str,
    raw_text: str,
    primary: str,
    secondary: list[str],
    tech_tags: list[str],
    how: str = "",
) -> tuple[str, str]:
    """Synthesize original reusable motion principles & code implementation recipe."""
    low = (raw_text + " " + how).lower()
    principles: list[str] = []
    recipe_parts: list[str] = []

    if primary == "hooks" or any(w in low for w in ("hook", "opening", "first 3", "slam", "contrast")):
        principles.append("Open immediately with concrete visual proof or high-contrast problem/result flip before explanation.")
    if primary == "product_demos" or "ui" in low or "saas" in low or "browser" in low:
        principles.append("Stage realistic interactive software chrome with purposeful cursor focus, active state changes, and zero dead chrome.")
    if primary == "coding_tutorials" or any(w in low for w in ("code", "terminal", "cli", "git", "diff", "syntax")):
        principles.append("Reveal code and terminal output incrementally with syntax hierarchy, cursor focus, and line-level highlight sweeps.")
    if primary == "ai_workflows" or any(w in low for w in ("agent", "workflow", "node", "pipeline", "diagram")):
        principles.append("Visualize multi-step AI pipelines via directional node-and-Bezier signal packets paired with camera focus transitions.")
    if primary == "animated_typography" or any(w in low for w in ("kinetic", "typography", "mask", "type", "caption")):
        principles.append("Drive kinetic headlines with masked slide-ins, asymmetric weight/color contrast, and tight phrase-synced rhythm.")
    if primary == "transitions" or any(w in low for w in ("morph", "match cut", "wipe", "whip", "tmix")):
        principles.append("Connect adjacent scenes through shared geometric anchors (match-cuts, shape morphs, or directional camera whips).")
    if primary == "camera_choreography" or any(w in low for w in ("camera", "zoom", "pan", "orbit", "dolly")):
        principles.append("Treat a persistent virtual camera track as primary storytelling: zoom into proof details and pull back for structural context.")
    if primary == "procedural_3d" or any(t in tech_tags for t in ("threejs", "webgl", "shader", "particles")):
        principles.append("Use procedural 3D hero forms with rim lighting and subtle parallax depth tied directly to beat emphasis.")
    if primary == "sound_sync" or "audio" in tech_tags or any(w in low for w in ("beat", "sfx", "voice", "tts", "sync")):
        principles.append("Lock visual cuts, cursor clicks, and reveal transients strictly onto voice timestamps and synthesized/SFX impact frames.")

    if not principles:
        principles.append("Synchronize clean geometric state changes with deterministic easing and clear focal hierarchy.")

    # Implementation recipe tuned for Shyam Decode V4 Chromium + GSAP + Three.js + FFmpeg runtime
    if "threejs" in tech_tags or "webgl" in tech_tags or primary == "procedural_3d":
        recipe_parts.append("Motion.film + M.hero3d Three.js scene driven by deterministic timeline fraction")
    if "svg" in tech_tags or primary == "ai_workflows":
        recipe_parts.append("SVG path length / stroke-dashoffset & packet interpolation along Bezier coordinates")
    if "canvas" in tech_tags:
        recipe_parts.append("Deterministic seed Canvas 2D offscreen noise/particles composited inside focal stage")
    if not recipe_parts:
        recipe_parts.append("GSAP timeline + custom cubic-bezier easing + CSS clip-path / transform camera rig")
    if "tmix" in low or "motion blur" in low:
        recipe_parts.append("Optional sub-frame shutter blur or FFmpeg tmix during whip cuts")

    return " ".join(principles[:3]), "; ".join(recipe_parts)


def detect_asset_requirements(
    raw_text: str,
    tech_tags: list[str],
    prompt_partial: bool = False,
    how: str = "",
) -> tuple[bool, bool, str]:
    """Return (is_incomplete, requires_external_assets, reason)."""
    reasons: list[str] = []
    if prompt_partial or len((raw_text or "").strip()) < 35:
        reasons.append("truncated or minimal prompt stub")
    if "ai-image" in tech_tags:
        reasons.append("tagged ai-image external asset workflow")
    m = EXTERNAL_ASSET_PATTERNS.search((raw_text or "") + " " + (how or ""))
    if m:
        reasons.append(f"references external tool/asset ({m.group(1)})")
    zm = ZH_EXTERNAL_PATTERNS.search((raw_text or "") + " " + (how or ""))
    if zm and "无外部素材" not in (raw_text or "") and "zero external" not in (raw_text or "").lower():
        reasons.append(f"references external material ({zm.group(1)})")

    is_incomplete = prompt_partial or len((raw_text or "").strip()) < 35
    requires_external = any(r for r in reasons if "truncated" not in r)
    return is_incomplete, requires_external, "; ".join(reasons)


def build_records() -> tuple[list[dict[str, Any]], dict[str, int]]:
    awesome_data = json.loads(AWESOME_JSON.read_text(encoding="utf-8"))
    opus_cases = json.loads(OPUS_CASES_JSON.read_text(encoding="utf-8"))
    curated_files = sorted(OPUS_PROMPTS_DIR.glob("*.md"))
    mm_lines = [
        json.loads(line)
        for line in MOTIONMAXXING_JSONL.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith('{"_meta"')
    ]

    stats = Counter({
        "raw_awesome": len(awesome_data),
        "raw_opus_cases": len(opus_cases),
        "raw_opus_curated": len(curated_files),
        "raw_motionmaxxing": len(mm_lines),
    })

    by_canon_url: dict[str, dict[str, Any]] = {}
    records: list[dict[str, Any]] = []

    def add_or_merge(rec: dict[str, Any]) -> None:
        cu = canonicalize_url(rec.get("source_url"))
        if cu and cu in by_canon_url:
            existing = by_canon_url[cu]
            existing["merged_sources"].append(rec["raw_id"])
            # Enrich missing tags / summary if curated source has fuller description
            for t in rec["tech_tags"]:
                if t not in existing["tech_tags"]:
                    existing["tech_tags"].append(t)
            if len(rec["translated_summary"]) > len(existing["translated_summary"]):
                existing["translated_summary"] = rec["translated_summary"]
            if rec["source_repo"] != existing["source_repo"] and rec["source_repo"] not in existing["license_note"]:
                existing["license_note"] = f"{existing['license_note']} | Merged: {rec['license_note']}"
            stats["deduplicated_merged"] += 1
            return
        if cu:
            by_canon_url[cu] = rec
        records.append(rec)

    # 1. Ingest 703 awesome-opus5-5-videos entries
    for idx, item in enumerate(awesome_data):
        raw_prompt = (item.get("prompt") or "").strip()
        tech_tags = list(item.get("tech_tags") or [])
        cat = item.get("category") or ""
        slug = item.get("slug") or f"awesome-{idx}"
        author = item.get("author") or "unknown"
        url = item.get("post_url") or ""
        cjk = contains_cjk(raw_prompt + " " + cat)
        trans = translate_cjk_terms(raw_prompt) if cjk else raw_prompt
        if len(trans) > 360:
            trans_summary = trans[:357] + "..."
        else:
            trans_summary = trans
        title = f"{slug} ({cat})"
        primary, secondary = classify_domains(trans + " " + slug, tech_tags, cat)
        principles, recipe = extract_principles(title, trans, primary, secondary, tech_tags)
        incomplete, ext_req, reason = detect_asset_requirements(raw_prompt, tech_tags, bool(item.get("prompt_partial")))
        rec = {
            "id": f"AO-{slug}",
            "raw_id": f"awesome:{slug}",
            "source_repo": "yihui-dev/awesome-opus5-5-videos",
            "source_url": url,
            "attribution_author": author,
            "license_note": "MIT License (awesome-opus5-5-videos)",
            "title": title,
            "raw_category": cat,
            "primary_domain": primary,
            "secondary_domains": secondary,
            "tech_tags": tech_tags,
            "had_cjk": cjk,
            "translated_summary": trans_summary,
            "principles": principles,
            "implementation_recipe": recipe,
            "is_incomplete": incomplete,
            "requires_external_assets": ext_req,
            "code_only_compatible": not ext_req,
            "asset_reason": reason,
            "merged_sources": [f"awesome:{slug}"],
        }
        add_or_merge(rec)

    # 2. Ingest 18 curated opus-video-prompts markdown files
    for md_path in curated_files:
        txt = md_path.read_text(encoding="utf-8")
        lines = txt.splitlines()
        h1 = lines[0].lstrip("# ").strip() if lines else md_path.stem
        author_m = re.search(r"\*\*作者\*\*[:：]\s*(.+)", txt)
        url_m = re.search(r"\*\*原帖 / 来源\*\*[:：]\s*(https?://\S+)", txt)
        prompt_m = re.search(r"```(?:text)?\s*(.*?)```", txt, re.S)
        raw_prompt = prompt_m.group(1).strip() if prompt_m else txt
        author = author_m.group(1).strip() if author_m else "unknown"
        url = url_m.group(1).strip() if url_m else ""
        cjk = contains_cjk(txt)
        trans_title = translate_cjk_terms(h1)
        trans_body = translate_cjk_terms(raw_prompt)
        summary = f"[{md_path.stem}] {trans_title} — {trans_body[:260]}"
        inferred_tags = [t for t in ("canvas", "svg", "threejs", "webgl", "gsap", "css", "pixel", "audio", "particles") if t in txt.lower()]
        primary, secondary = classify_domains(summary + " " + txt, inferred_tags, h1)
        principles, recipe = extract_principles(trans_title, summary + " " + txt, primary, secondary, inferred_tags)
        incomplete, ext_req, reason = detect_asset_requirements(txt, inferred_tags, len(raw_prompt) < 40)
        rec = {
            "id": f"OC-{md_path.stem}",
            "raw_id": f"opus_curated:{md_path.name}",
            "source_repo": "joeseesun/opus-video-prompts",
            "source_url": url,
            "attribution_author": author,
            "license_note": "Original author copyright per opus-video-prompts; retain author & post URL attribution",
            "title": f"{md_path.stem}: {trans_title}",
            "raw_category": "curated_prompt",
            "primary_domain": primary,
            "secondary_domains": secondary,
            "tech_tags": inferred_tags,
            "had_cjk": cjk,
            "translated_summary": summary,
            "principles": principles,
            "implementation_recipe": recipe,
            "is_incomplete": incomplete,
            "requires_external_assets": ext_req,
            "code_only_compatible": not ext_req,
            "asset_reason": reason,
            "merged_sources": [f"opus_curated:{md_path.name}"],
        }
        add_or_merge(rec)

    # 3. Ingest 54 opus-video-prompts cases.json entries
    for idx, c in enumerate(opus_cases):
        cat = c.get("category") or ""
        title_zh = c.get("title") or ""
        how = c.get("how") or ""
        author = c.get("author") or "unknown"
        url = c.get("url") or ""
        cjk = contains_cjk(cat + title_zh + how)
        trans_cat = translate_cjk_terms(cat)
        trans_title = translate_cjk_terms(title_zh)
        trans_how = translate_cjk_terms(how)
        summary = f"{trans_title} ({trans_cat}) — Method: {trans_how}"
        inferred_tags = [t for t in ("canvas", "svg", "threejs", "webgl", "gsap", "css", "audio", "remotion") if t in (how + title_zh).lower()]
        primary, secondary = classify_domains(summary, inferred_tags, cat)
        principles, recipe = extract_principles(trans_title, summary, primary, secondary, inferred_tags, trans_how)
        incomplete, ext_req, reason = detect_asset_requirements(how + " " + title_zh, inferred_tags, len(how) < 12, how)
        rec = {
            "id": f"OP-{idx+1:02d}",
            "raw_id": f"opus_case:{idx+1:02d}",
            "source_repo": "joeseesun/opus-video-prompts",
            "source_url": url,
            "attribution_author": author,
            "license_note": "Original author copyright per opus-video-prompts; retain author & post URL attribution",
            "title": trans_title,
            "raw_category": cat,
            "primary_domain": primary,
            "secondary_domains": secondary,
            "tech_tags": inferred_tags,
            "had_cjk": cjk,
            "translated_summary": summary,
            "principles": principles,
            "implementation_recipe": recipe,
            "is_incomplete": incomplete,
            "requires_external_assets": ext_req,
            "code_only_compatible": not ext_req,
            "asset_reason": reason,
            "merged_sources": [f"opus_case:{idx+1:02d}"],
        }
        add_or_merge(rec)

    # 4. Ingest 716 motionmaxxing library records (PR principles, PM moments, PL templates)
    for row in mm_lines:
        rid = str(row.get("id") or "")
        kind = str(row.get("kind") or "moment")
        body = " ".join(
            str(v)
            for k, v in row.items()
            if k not in ("id", "kind", "tags") and v
        )
        # Skip duplicate titles if exact body hash isn't needed; Motionmaxxing IDs are distinct PR/PM/PL
        tags = list(row.get("tags") or [])
        title = str(row.get("title") or row.get("name") or row.get("moment") or rid)
        # Include helpful fields cleanly in summary
        summary = f"[{kind.upper()}] {title}: {body[:280]}"
        primary, secondary = classify_domains(summary, tags, kind)
        principles, recipe = extract_principles(title, summary, primary, secondary, tags)
        incomplete, ext_req, reason = detect_asset_requirements(summary, tags, False)
        rec = {
            "id": f"MM-{rid}",
            "raw_id": f"motionmaxxing:{rid}",
            "source_repo": "Tejashmakwana/motionmaxxing",
            "source_url": "https://github.com/Tejashmakwana/motionmaxxing",
            "attribution_author": "Tejashmakwana (Motionmaxxing)",
            "license_note": "Apache-2.0 License (Motionmaxxing)",
            "title": f"{rid}: {title}",
            "raw_category": kind,
            "primary_domain": primary,
            "secondary_domains": secondary,
            "tech_tags": tags + ["gsap", "motionmaxxing"],
            "had_cjk": False,
            "translated_summary": summary,
            "principles": principles,
            "implementation_recipe": recipe,
            "is_incomplete": incomplete,
            "requires_external_assets": ext_req,
            "code_only_compatible": not ext_req,
            "asset_reason": reason,
            "merged_sources": [f"motionmaxxing:{rid}"],
        }
        # Do not collapse distinct Motionmaxxing records into one URL bucket
        rec_no_merge = dict(rec)
        rec_no_merge["source_url"] = f"https://github.com/Tejashmakwana/motionmaxxing#{rid}"
        add_or_merge(rec_no_merge)

    stats["canonical_total"] = len(records)
    return records, dict(stats)


def write_sqlite(records: list[dict[str, Any]], stats: dict[str, int]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA journal_mode=WAL;")
    con.executescript("""
    CREATE TABLE metadata (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    );

    CREATE TABLE techniques (
        id TEXT PRIMARY KEY,
        source_repo TEXT NOT NULL,
        source_url TEXT,
        attribution_author TEXT NOT NULL,
        license_note TEXT NOT NULL,
        title TEXT NOT NULL,
        raw_category TEXT,
        primary_domain TEXT NOT NULL,
        secondary_domains_json TEXT NOT NULL,
        tech_tags_json TEXT NOT NULL,
        had_cjk INTEGER NOT NULL,
        translated_summary TEXT NOT NULL,
        principles TEXT NOT NULL,
        implementation_recipe TEXT NOT NULL,
        is_incomplete INTEGER NOT NULL,
        requires_external_assets INTEGER NOT NULL,
        code_only_compatible INTEGER NOT NULL,
        asset_reason TEXT,
        merged_sources_json TEXT NOT NULL
    );

    CREATE VIRTUAL TABLE techniques_fts USING fts5(
        id UNINDEXED,
        title,
        primary_domain,
        secondary_domains,
        tech_tags,
        translated_summary,
        principles,
        implementation_recipe,
        tokenize='porter unicode61'
    );
    """)

    for k, v in stats.items():
        con.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", (k, str(v)))

    for r in records:
        con.execute(
            """
            INSERT INTO techniques (
                id, source_repo, source_url, attribution_author, license_note,
                title, raw_category, primary_domain, secondary_domains_json,
                tech_tags_json, had_cjk, translated_summary, principles,
                implementation_recipe, is_incomplete, requires_external_assets,
                code_only_compatible, asset_reason, merged_sources_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                r["id"],
                r["source_repo"],
                r["source_url"],
                r["attribution_author"],
                r["license_note"],
                r["title"],
                r["raw_category"],
                r["primary_domain"],
                json.dumps(r["secondary_domains"]),
                json.dumps(r["tech_tags"]),
                1 if r["had_cjk"] else 0,
                r["translated_summary"],
                r["principles"],
                r["implementation_recipe"],
                1 if r["is_incomplete"] else 0,
                1 if r["requires_external_assets"] else 0,
                1 if r["code_only_compatible"] else 0,
                r["asset_reason"],
                json.dumps(r["merged_sources"]),
            ),
        )

    con.executescript("""
    INSERT INTO techniques_fts(
        id, title, primary_domain, secondary_domains, tech_tags,
        translated_summary, principles, implementation_recipe
    )
    SELECT
        id, title, primary_domain, secondary_domains_json, tech_tags_json,
        translated_summary, principles, implementation_recipe
    FROM techniques;
    """)
    con.commit()

    # Summarize for report
    domain_counts = con.execute(
        "SELECT primary_domain, COUNT(*) FROM techniques GROUP BY primary_domain ORDER BY COUNT(*) DESC"
    ).fetchall()
    code_only_count = con.execute("SELECT COUNT(*) FROM techniques WHERE code_only_compatible = 1").fetchone()[0]
    ext_count = con.execute("SELECT COUNT(*) FROM techniques WHERE requires_external_assets = 1").fetchone()[0]
    inc_count = con.execute("SELECT COUNT(*) FROM techniques WHERE is_incomplete = 1").fetchone()[0]
    cjk_count = con.execute("SELECT COUNT(*) FROM techniques WHERE had_cjk = 1").fetchone()[0]
    con.close()

    lines = [
        "# Editorial Motion V4 — Motion Intelligence Library Audit",
        "",
        "## Ingest & Deduplication Counts",
        f"- `awesome-opus5-5-videos` raw rows: **{stats['raw_awesome']}** (MIT License)",
        f"- `opus-video-prompts/cases.json` raw cases: **{stats['raw_opus_cases']}** (Author attribution retained)",
        f"- `opus-video-prompts/prompts/*.md` curated files: **{stats['raw_opus_curated']}** (Author attribution retained)",
        f"- `motionmaxxing/library/moments.jsonl` rows: **{stats['raw_motionmaxxing']}** (Apache-2.0 License)",
        f"- Overlapping URL/source merges deduplicated: **{stats['deduplicated_merged']}**",
        f"- Canonical entries indexed in SQLite FTS5 (`motion_intel.sqlite`): **{stats['canonical_total']}**",
        f"- Chinese/CJK entries translated offline via motion glossary: **{cjk_count}**",
        f"- Code-only compatible techniques (`code_only_compatible = 1`): **{code_only_count}**",
        f"- Flagged as requiring external assets/tools (`requires_external_assets = 1`): **{ext_count}**",
        f"- Flagged as incomplete/minimal stubs (`is_incomplete = 1`): **{inc_count}**",
        "",
        "## Domain Classification Breakdown",
    ]
    for dom, cnt in domain_counts:
        lines.append(f"- `{dom}`: **{cnt}**")
    lines.extend([
        "",
        "## Attribution & Licensing Compliance",
        "- `yihui-dev/awesome-opus5-5-videos`: MIT License.",
        "- `joeseesun/opus-video-prompts`: Original prompt copyrights remain with cited authors; source author + URL preserved in SQLite `attribution_author` & `source_url`.",
        "- `Tejashmakwana/motionmaxxing`: Apache-2.0 (`LICENSE` & `NOTICE` preserved under `.agents/skills/motionmaxxing/`).",
        "- Original reusable principles (`principles` & `implementation_recipe`) are synthesized from these references without verbatim copying or external paid APIs.",
    ])
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    records, stats = build_records()
    write_sqlite(records, stats)
    print(json.dumps(stats, indent=2))
    print(f"Wrote {DB_PATH} ({DB_PATH.stat().st_size} bytes)")
    print(f"Wrote {REPORT_PATH}")


if __name__ == "__main__":
    main()
