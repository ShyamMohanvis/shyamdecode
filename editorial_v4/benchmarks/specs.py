"""Three full 35-50s Shyam Decode Editorial Motion V4 benchmark specifications.

A: ep019-google-jules (48.27s) — AI Agent Workflow Explainer
B: ep020-elevenlabs-80lakh (45.562s) — Premium AI Tool Feature Demo
C: ep017-claude-free-models (35.02s) — Coding & Automation Tutorial

Every custom visual is 100% code-generated via Editorial V4 + Motionmaxxing.
Timings match each episode's pre-existing Viraj WAV timestamps 1:1.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[2]))


def _load_json(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8"))


def build_benchmark_a_jules() -> dict[str, Any]:
    ts = _load_json(ROOT / "episodes" / "ep019-google-jules" / "audio" / "voice_timestamps.json")
    c = ts["chunks"]
    total = float(ts["total_duration"])  # 48.27

    scenes = [
        {
            "id": "s01_hook",
            "start": c[0]["start"],
            "end": c[1]["start"],  # 0.0 -> 6.493
            "is_red": True,
            "eyebrow": "01 · ASYNC AI AGENT",
            "headline_lines": [
                {"text": "BROKEN REPO", "accent_class": ""},
                {"text": "FIXED OVERNIGHT", "accent_class": "v4-accent-gold"},
            ],
            "hero3d": "agent_core",
            "component": "result_hook",
            "intel_domain": "hooks",
            "intel_query": "result first hook 3d hero overnight automated proof",
            "camera_keys": [[0.0, {"scale": 1.02}], [0.45, {"scale": 1.0}], [1.0, {"scale": 1.04}]],
            "props": {
                "badge": "PULL REQUEST #42 MERGE READY",
                "stat_from": 0,
                "stat_to": 15,
                "stat_suffix": " FREE / DAY",
                "stat_label": "Cloud Tasks While You Sleep",
                "chips": ["14/14 TESTS PASS", "0% LOCAL RAM"],
            },
        },
        {
            "id": "s02_jules_browser",
            "start": c[1]["start"],
            "end": c[3]["start"],  # 6.493 -> 13.431
            "is_red": False,
            "eyebrow": "02 · JULES.GOOGLE WORKFLOW",
            "headline_lines": [
                {"text": "CONNECT GITHUB", "accent_class": ""},
                {"text": "ASSIGN 1 TASK", "accent_class": "v4-accent-red"},
            ],
            "component": "browser_demo",
            "intel_domain": "product_demos",
            "intel_query": "browser interface cursor click github prompt workflow",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.4, {"scale": 1.06, "y": -32}, "softLand"], [1.0, {"scale": 1.0, "y": 0}]],
            "props": {
                "url": "https://jules.google/repos/my-startup/api",
                "panel_kicker": "GEMINI 2.5 PRO SANDBOX",
                "panel_title": "Prompt: Fix auth bug + pass all tests",
                "cta_btn": "RUN CLOUD TASK",
                "rows": [
                    {"name": "1. Clone Repository", "sub": "Isolated ephemeral Linux container", "tag": "SYNCED", "tag_bg": "#168A35"},
                    {"name": "2. Diagnose auth_guard.py", "sub": "Reproduced 3 failing edge cases", "tag": "TRACED", "tag_bg": "#AE0805"},
                    {"name": "3. Generate Async Fix", "sub": "Writing patch + regression unit tests", "tag": "RUNNING", "tag_bg": "#240806"},
                ],
                "result_pill": "SANDBOX VERIFIED · PATCH READY",
            },
        },
        {
            "id": "s03_cost_contrast",
            "start": c[3]["start"],
            "end": c[5]["start"],  # 13.431 -> 20.973
            "is_red": True,
            "eyebrow": "03 · ZERO SUBSCRIPTION",
            "headline_lines": [
                {"text": "RS 0 PER MONTH", "accent_class": "v4-accent-gold"},
                {"text": "DAILY FREE QUOTA", "accent_class": ""},
            ],
            "component": "before_after",
            "intel_domain": "hooks",
            "intel_query": "asymmetric before after price contrast transformation",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.35, {"scale": 1.04}], [1.0, {"scale": 1.0}]],
            "props": {
                "before_label": "TYPICAL PAID CLOUD AGENTS",
                "before_value": "Rs 3,000 / month",
                "before_tag": "CARD REQUIRED",
                "after_label": "GOOGLE JULES (GMAIL)",
                "after_value": "15 FREE / DAY",
                "after_points": [
                    "Standard @gmail.com login works",
                    "Runs 3 parallel tasks at once",
                    "Zero credit card or API billing",
                ],
            },
        },
        {
            "id": "s04_parallel_vms",
            "start": c[5]["start"],
            "end": c[7]["end"],  # 20.973 -> 28.354
            "is_red": False,
            "eyebrow": "04 · MULTI-AGENT DAG",
            "headline_lines": [
                {"text": "0% LAPTOP RAM", "accent_class": "v4-accent-green"},
                {"text": "3 CLOUD VMS LIVE", "accent_class": "v4-accent-red"},
            ],
            "hero3d": "agent_core",
            "component": "agent_workflow",
            "intel_domain": "ai_workflows",
            "intel_query": "multi agent workflow diagram svg bezier nodes parallel execution",
            "camera_keys": [[0.0, {"scale": 0.98}], [0.55, {"scale": 1.03}], [1.0, {"scale": 1.0}]],
            "props": {
                "title": "JULES PARALLEL VM ORCHESTRATOR",
            },
        },
        {
            "id": "s05_diff_review",
            "start": c[7]["end"],
            "end": c[9]["end"],  # 28.354 -> 37.702
            "is_red": False,
            "eyebrow": "05 · HONEST LIMIT",
            "headline_lines": [
                {"text": "CHECK DIFF FIRST", "accent_class": ""},
                {"text": "THEN MERGE PR", "accent_class": "v4-accent-red"},
            ],
            "component": "code_terminal",
            "intel_domain": "coding_tutorials",
            "intel_query": "code editor diff review terminal typing verification",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.5, {"scale": 1.04, "y": -20}], [1.0, {"scale": 1.0, "y": 0}]],
            "props": {
                "filename": "PR #42 · src/auth/jwt_guard.py",
                "status_pill": "VERIFY BEFORE MERGE",
                "cps": 30,
                "code_html": (
                    '<span class="v4-tok-kw">def</span> verify_token(tok: <span class="v4-tok-key">str</span>):\n'
                    '  <span class="v4-tok-kw">if not</span> tok: <span class="v4-tok-kw">raise</span> AuthError()\n'
                    '  claims = jwt.decode(tok, leeway=<span class="v4-tok-num">15</span>)\n'
                    '  <span class="v4-tok-kw">return</span> session_ok(claims)'
                ),
                "terminal_logs": [
                    {"prefix": "[DIFF]", "text": "+24 lines added  -6 stale guards removed", "color": "#F5B82E", "active": True},
                    {"prefix": "[TEST]", "text": "pytest tests/auth/ -> 14 passed in 0.41s", "color": "#7EE787"},
                    {"prefix": "[GATE]", "text": "Always review diff before clicking Merge", "color": "#FF7B72"},
                ],
            },
        },
        {
            "id": "s06_cta",
            "start": c[9]["end"],
            "end": total,  # 37.702 -> 48.27
            "is_red": True,
            "eyebrow": "06 · GET FULL KIT",
            "headline_lines": [
                {"text": "FOLLOW + COMMENT", "accent_class": ""},
                {"text": "\"JULES\" FOR DM", "accent_class": "v4-accent-gold"},
            ],
            "component": "dynamic_cta",
            "intel_domain": "animated_typography",
            "intel_query": "dynamic cta comment keyword typing animation",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.96, {"scale": 1.06}, "cruise"], [1.0, {"scale": 1.06}]],
            "props": {
                "keyword": "JULES",
                "dm_preview": "Direct jules.google link + workflow prompts in your DM!",
            },
        },
    ]

    cap_map = {
        "01_hook": ('Bina laptop chhuye <span class="v4-cap-hi">PR READY!</span>', "Bina laptop chhuye PR READY!"),
        "02_jules": ('<span class="v4-cap-hi">jules.google</span> pe GitHub jodo.', "jules.google pe GitHub jodo."),
        "03_task": ('Task likho: <span class="v4-cap-hi">Fix bug + Pass tests!</span>', "Task likho: Fix bug + Pass tests!"),
        "04_paid": ('Paid agents: <span class="v4-cap-hi">Rs 3,000/month!</span>', "Paid agents: Rs 3,000/month!"),
        "05_free": ('Google Jules: <span class="v4-cap-hi">15 tasks/day FREE!</span>', "Google Jules: 15 tasks/day FREE!"),
        "06_noram": ('Laptop <span class="v4-cap-hi">RAM zero</span> use hoti hai!', "Laptop RAM zero use hoti hai!"),
        "07_vms": ('Ek saath <span class="v4-cap-hi">3 Cloud VMs</span> live hain!', "Ek saath 3 Cloud VMs live hain!"),
        "08_limit": ('Ek honest <span class="v4-cap-hi">rule</span>:', "Ek honest rule:"),
        "09_review": ('Merge se pehle <span class="v4-cap-hi">DIFF REVIEW</span> karo!', "Merge se pehle DIFF REVIEW karo!"),
        "10_cta": ('Link aur <span class="v4-cap-hi">prompts</span> chahiye?', "Link aur prompts chahiye?"),
        "11_follow": ('Follow + comment <span class="v4-cap-hi">JULES!</span>', "Follow + comment JULES!"),
        "12_loop": ('Free coding kit <span class="v4-cap-hi">direct DM</span> mein!', "Free coding kit direct DM mein!"),
    }
    captions = [
        {"id": ch["id"], "start": ch["start"], "end": ch["end"], "html": cap_map[ch["id"]][0], "plain_text": cap_map[ch["id"]][1]}
        for ch in c
    ]
    sfx = [
        {"t": 0.1, "sfx": "impacts/08-editorial-slam.wav", "gain": -12},
        {"t": c[1]["start"], "sfx": "transitions/01-whoosh-fast.wav", "gain": -15},
        {"t": c[3]["start"], "sfx": "impacts/09-bass-boom-tail.wav", "gain": -12},
        {"t": c[5]["start"], "sfx": "suspense/16-tension-riser.wav", "gain": -14},
        {"t": c[7]["end"], "sfx": "ui/12-soft-click.wav", "gain": -12},
        {"t": c[9]["end"], "sfx": "notifications/21-success-chime.wav", "gain": -12},
    ]
    return {
        "episode_id": "ep019_google_jules_v4",
        "title": "Benchmark A — Google Jules Multi-Agent Cloud VM Workflow",
        "duration": total,
        "fps": 30,
        "seed": 20260419,
        "scenes": scenes,
        "captions": captions,
        "sfx_events": sfx,
    }


def build_benchmark_b_elevenlabs() -> dict[str, Any]:
    ts = _load_json(ROOT / "episodes" / "ep020-elevenlabs-80lakh" / "audio" / "voice_timestamps.json")
    c = ts["chunks"]
    total = float(ts["total_duration"])  # 45.562

    scenes = [
        {
            "id": "s01_credits_hook",
            "start": c[0]["start"],
            "end": c[1]["end"],  # 0.0 -> 7.221
            "is_red": True,
            "eyebrow": "01 · LIVE PROOF",
            "headline_lines": [
                {"text": "80 LAKH CREDITS", "accent_class": "v4-accent-gold"},
                {"text": "ONE PROMO UNLOCK", "accent_class": ""},
            ],
            "hero3d": "audio_prism",
            "component": "result_hook",
            "intel_domain": "hooks",
            "intel_query": "number count up animated credits hook audio 3d prism",
            "camera_keys": [[0.0, {"scale": 1.03}], [0.5, {"scale": 1.0}], [1.0, {"scale": 1.05}]],
            "props": {
                "badge": "PRO CREATOR QUOTA VERIFIED",
                "stat_from": 20000,
                "stat_to": 8000000,
                "stat_format": "comma",
                "stat_label": "Free Studio Credits Active",
                "chips": ["PRO PLAN ACTIVE", "ZERO CARD CHARGE"],
            },
        },
        {
            "id": "s02_cost_flip",
            "start": c[2]["start"],
            "end": c[3]["end"],  # 7.221 -> 14.89
            "is_red": False,
            "eyebrow": "02 · PLAN CONTRAST",
            "headline_lines": [
                {"text": "$19 / MONTH PRO", "accent_class": ""},
                {"text": "UNLOCKED FREE", "accent_class": "v4-accent-red"},
            ],
            "component": "before_after",
            "intel_domain": "product_demos",
            "intel_query": "asymmetric before after plan upgrade free credits comparison",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.5, {"scale": 1.04}], [1.0, {"scale": 1.0}]],
            "props": {
                "before_label": "STANDARD FREE TIER",
                "before_value": "20,000 Credits · $19/mo Pro",
                "before_tag": "LIMITED",
                "after_label": "PROMO UNLOCKED STUDIO",
                "after_value": "80,00,000 FREE",
                "after_points": [
                    "Commercial Pro audio export unlocked",
                    "Instant voice cloning enabled",
                    "Hours of clean Hindi/English narration",
                ],
            },
        },
        {
            "id": "s03_promo_apply",
            "start": c[4]["start"],
            "end": c[5]["end"],  # 14.89 -> 22.028
            "is_red": False,
            "eyebrow": "03 · UPGRADE SCREEN",
            "headline_lines": [
                {"text": "PASTE PROMO CODE", "accent_class": ""},
                {"text": "CLICK APPLY", "accent_class": "v4-accent-green"},
            ],
            "component": "browser_demo",
            "intel_domain": "product_demos",
            "intel_query": "promo checkout ui morph cursor press apply button",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.42, {"scale": 1.08, "y": -28}, "softLand"], [1.0, {"scale": 1.0, "y": 0}]],
            "props": {
                "url": "https://studio.voiceai.app/billing/upgrade",
                "panel_kicker": "PROMO REDEMPTION",
                "panel_title": "Code: STUDIO-FREE-PRO",
                "cta_btn": "APPLY CODE",
                "rows": [
                    {"name": "Starter Credit Pool", "sub": "Default signup allocation", "tag": "20,000", "tag_bg": "#7B0504"},
                    {"name": "Creator Bonus Pack", "sub": "Verified promo voucher applied", "tag": "+7,980,000", "tag_bg": "#168A35"},
                    {"name": "Account Plan Status", "sub": "Instant tier upgrade active", "tag": "PRO ACTIVE", "tag_bg": "#240806"},
                ],
                "result_pill": "8,000,000 CREDITS ACTIVE NOW",
            },
        },
        {
            "id": "s04_voice_tts",
            "start": c[6]["start"],
            "end": c[7]["end"],  # 22.028 -> 30.269
            "is_red": True,
            "eyebrow": "04 · VOICE STUDIO",
            "headline_lines": [
                {"text": "CLONE + GENERATE", "accent_class": "v4-accent-gold"},
                {"text": "4 SEC STUDIO WAV", "accent_class": ""},
            ],
            "hero3d": "audio_prism",
            "component": "data_viz",
            "intel_domain": "sound_sync",
            "intel_query": "audio waveform spectrum voice clone synthesis speed chart",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.6, {"scale": 1.04}], [1.0, {"scale": 1.0}]],
            "props": {
                "bars": [
                    {"label": "VOICE CLONE MATCH", "value_text": "98% CLARITY", "pct": 96, "color": "#168A35"},
                    {"label": "HINGLISH TTS RENDER", "value_text": "4.0 SEC READY", "pct": 88, "color": "#AE0805"},
                    {"label": "EXPORT SAMPLE RATE", "value_text": "48 KHZ STUDIO", "pct": 94, "color": "#240806"},
                ],
            },
        },
        {
            "id": "s05_library_tip",
            "start": c[8]["start"],
            "end": c[8]["end"],  # 30.269 -> 35.994
            "is_red": False,
            "eyebrow": "05 · PRO WORKFLOW TIP",
            "headline_lines": [
                {"text": "SELECT VOICE FIRST", "accent_class": "v4-accent-red"},
                {"text": "BEFORE GENERATE", "accent_class": ""},
            ],
            "component": "api_flow",
            "intel_domain": "product_demos",
            "intel_query": "step checklist validation prevent generate error api status",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.45, {"scale": 1.05, "y": -16}], [1.0, {"scale": 1.0, "y": 0}]],
            "props": {
                "url": "https://studio.voiceai.app/speech-synthesis",
                "panel_kicker": "AVOID FAILED RUNS",
                "panel_title": "Select Voice Preset First",
                "cta_btn": "LOCK VOICE",
                "rows": [
                    {"name": "Step 1 · Open Voice Library", "sub": "Pick default / cloned voice ID", "tag": "SELECTED", "tag_bg": "#168A35"},
                    {"name": "Step 2 · Paste Script Text", "sub": "Latin Hinglish or Devanagari text", "tag": "READY", "tag_bg": "#240806"},
                ],
                "result_pill": "AUDIO GENERATED IN 4.0 SEC",
            },
        },
        {
            "id": "s06_cta",
            "start": c[9]["start"],
            "end": total,  # 35.994 -> 45.562
            "is_red": True,
            "eyebrow": "06 · CLAIM CODE",
            "headline_lines": [
                {"text": "FOLLOW + COMMENT", "accent_class": ""},
                {"text": "\"ELEVEN\" FOR DM", "accent_class": "v4-accent-gold"},
            ],
            "component": "dynamic_cta",
            "intel_domain": "hooks",
            "intel_query": "comment keyword dm funnel interactive cta animation",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.96, {"scale": 1.06}, "cruise"], [1.0, {"scale": 1.06}]],
            "props": {
                "keyword": "ELEVEN",
                "dm_preview": "Official site link + active promo code sent straight to DM!",
            },
        },
    ]

    cap_map = {
        "01_hook": ('Screen pe <span class="v4-cap-hi">80 LAKH credits</span> promo code se!', "Screen pe 80 LAKH credits promo code se!"),
        "02_how": ('Live proof dekho — <span class="v4-cap-hi">bilkul FREE!</span>', "Live proof dekho - bilkul FREE!"),
        "03_before": ('Normal account: sirf <span class="v4-cap-hi">20,000 credits.</span>', "Normal account: 20,000 credits."),
        "04_cost": ('Pro plan <span class="v4-cap-hi">$19/mo</span> — par yeh code...', "Pro plan $19/mo - par yeh code..."),
        "05_upgrade": ('Upgrade pe code <span class="v4-cap-hi">Apply dabao!</span>', "Upgrade pe code Apply dabao!"),
        "06_jump": ('Pro plan ACTIVE + <span class="v4-cap-hi">80 LAKH credits!</span>', "Pro plan ACTIVE + 80 LAKH credits!"),
        "07_clone": ('Voice Clone mein <span class="v4-cap-hi">awaaz clone</span> karo!', "Voice Clone mein awaaz clone karo!"),
        "08_tts": ('Script daalo — <span class="v4-cap-hi">4 sec</span> mein audio ready!', "Script daalo - 4 sec audio ready!"),
        "09_tip": ('Yaad rakhna: pehle <span class="v4-cap-hi">Voice select</span> karo!', "Yaad rakhna: pehle Voice select karo!"),
        "10_follow": ('Follow + comment <span class="v4-cap-hi">ELEVEN!</span>', "Follow + comment ELEVEN!"),
        "11_loop": ('Link aur code <span class="v4-cap-hi">direct DM</span> mein!', "Link aur code direct DM mein!"),
    }
    captions = [
        {"id": ch["id"], "start": ch["start"], "end": ch["end"], "html": cap_map[ch["id"]][0], "plain_text": cap_map[ch["id"]][1]}
        for ch in c
    ]
    sfx = [
        {"t": 0.1, "sfx": "impacts/08-editorial-slam.wav", "gain": -12},
        {"t": c[2]["start"], "sfx": "transitions/01-whoosh-fast.wav", "gain": -15},
        {"t": c[4]["start"], "sfx": "ui/12-soft-click.wav", "gain": -12},
        {"t": c[6]["start"], "sfx": "suspense/16-tension-riser.wav", "gain": -14},
        {"t": c[9]["start"], "sfx": "notifications/21-success-chime.wav", "gain": -12},
    ]
    return {
        "episode_id": "ep020_elevenlabs_v4",
        "title": "Benchmark B — ElevenLabs 80 Lakh Free Credits Feature Demo",
        "duration": total,
        "fps": 30,
        "seed": 20260420,
        "scenes": scenes,
        "captions": captions,
        "sfx_events": sfx,
    }


def build_benchmark_c_claude() -> dict[str, Any]:
    sched = _load_json(ROOT / "episodes" / "ep017-claude-free-models" / "beat_timing_schedule.json")
    total = float(sched[-1]["end"])  # 35.02

    scenes = [
        {
            "id": "s01_hook",
            "start": sched[0]["start"],
            "end": sched[1]["start"],  # 0.0 -> 3.18
            "is_red": True,
            "eyebrow": "01 · 60 SEC CLAUDE SETUP",
            "headline_lines": [
                {"text": "ALL CLAUDE MODELS", "accent_class": ""},
                {"text": "FREE IN 60 SEC", "accent_class": "v4-accent-gold"},
            ],
            "hero3d": "code_cube",
            "component": "result_hook",
            "intel_domain": "hooks",
            "intel_query": "60 second quick coding setup 3d cube free models hook",
            "camera_keys": [[0.0, {"scale": 1.03}], [1.0, {"scale": 1.0}]],
            "props": {
                "badge": "DESKTOP + CLI DEVELOPER MODE",
                "stat_from": 1,
                "stat_to": 18,
                "stat_suffix": " MODELS",
                "stat_label": "Opus · Sonnet · Haiku · Fable",
                "chips": ["1 FREE API KEY", "ZERO MONTHLY FEE"],
            },
        },
        {
            "id": "s02_picker",
            "start": sched[1]["start"],
            "end": sched[2]["start"],  # 3.18 -> 12.58
            "is_red": False,
            "eyebrow": "02 · SINGLE PICKER",
            "headline_lines": [
                {"text": "HAR MODEL KE", "accent_class": ""},
                {"text": "AAGE FREE TAG", "accent_class": "v4-accent-red"},
            ],
            "component": "ui_morph",
            "intel_domain": "coding_tutorials",
            "intel_query": "model picker list animated ui selection free badge",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.5, {"scale": 1.05, "y": -20}, "softLand"], [1.0, {"scale": 1.0, "y": 0}]],
            "props": {
                "url": "claude://desktop/model-selector",
                "panel_kicker": "CUSTOM 3RD-PARTY ENDPOINT",
                "panel_title": "Select Model Tier",
                "cta_btn": "ENABLE ALL",
                "rows": [
                    {"name": "Claude Opus 4.6", "sub": "Deep reasoning & architecture", "tag": "FREE", "tag_bg": "#168A35"},
                    {"name": "Claude Sonnet", "sub": "Fast daily coding workflow", "tag": "FREE", "tag_bg": "#168A35"},
                    {"name": "Claude Haiku + Fable", "sub": "Instant automation scripts", "tag": "FREE", "tag_bg": "#168A35"},
                ],
                "result_pill": "ALL 18 MODELS UNLOCKED IN 1 PICKER",
            },
        },
        {
            "id": "s03_api_key",
            "start": sched[2]["start"],
            "end": sched[4]["start"],  # 12.58 -> 17.73
            "is_red": True,
            "eyebrow": "03 · INSTANT API KEY",
            "headline_lines": [
                {"text": "1 FREE KEY =", "accent_class": ""},
                {"text": "SAARE MODELS ON", "accent_class": "v4-accent-gold"},
            ],
            "component": "api_flow",
            "intel_domain": "coding_tutorials",
            "intel_query": "api key generation authorization request response 200 ok",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.45, {"scale": 1.05}], [1.0, {"scale": 1.0}]],
            "props": {
                "url": "https://key-portal.provider/tokens",
                "panel_kicker": "ONE-CLICK TOKEN GEN",
                "panel_title": "sk-free-claude-••••9f4a",
                "cta_btn": "GENERATE KEY",
                "rows": [
                    {"name": "POST /v1/auth/create-key", "sub": "Scope: chat + inference-routing", "tag": "200 OK", "tag_bg": "#168A35"},
                    {"name": "Key Status Check", "sub": "Synced to local Desktop profile", "tag": "ACTIVE", "tag_bg": "#240806"},
                ],
                "result_pill": "KEY ACTIVE · READY TO PASTE",
            },
        },
        {
            "id": "s04_dev_mode_code",
            "start": sched[4]["start"],
            "end": sched[6]["start"],  # 17.73 -> 25.63
            "is_red": False,
            "eyebrow": "04 · CLAUDE DESKTOP CONFIG",
            "headline_lines": [
                {"text": "DEVELOPER MODE ->", "accent_class": ""},
                {"text": "3RD PARTY INFERENCE", "accent_class": "v4-accent-red"},
            ],
            "hero3d": "code_cube",
            "component": "code_terminal",
            "intel_domain": "coding_tutorials",
            "intel_query": "syntax highlighted json config terminal developer mode tutorial",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.55, {"scale": 1.04, "y": -18}], [1.0, {"scale": 1.0, "y": 0}]],
            "props": {
                "filename": "Help -> Troubleshooting -> Developer Mode",
                "status_pill": "PASTE KEY & SAVE",
                "cps": 32,
                "code_html": (
                    '{\n'
                    '  <span class="v4-tok-key">"developerMode"</span>: <span class="v4-tok-kw">true</span>,\n'
                    '  <span class="v4-tok-key">"thirdPartyInference"</span>: <span class="v4-tok-kw">true</span>,\n'
                    '  <span class="v4-tok-key">"apiKey"</span>: <span class="v4-tok-str">"sk-free-9f4a"</span>\n'
                    '}'
                ),
                "terminal_logs": [
                    {"prefix": "1.", "text": "Open Claude -> Troubleshooting -> Dev Mode", "color": "#F5B82E"},
                    {"prefix": "2.", "text": "Open 3rd Party Inference -> Paste API key", "color": "#7EE787", "active": True},
                    {"prefix": "3.", "text": "Model Picker now shows 18 FREE models", "color": "#79C0FF"},
                ],
            },
        },
        {
            "id": "s05_cta_comment",
            "start": sched[6]["start"],
            "end": sched[7]["end"],  # 25.63 -> 32.66 (7.03s)
            "is_red": False,
            "eyebrow": "05 · GET COMPLETE GUIDE",
            "headline_lines": [
                {"text": "COMMENT KARO", "accent_class": ""},
                {"text": "\"CLAUDE\" FOR LINK", "accent_class": "v4-accent-red"},
            ],
            "component": "browser_demo",
            "intel_domain": "product_demos",
            "intel_query": "comment trigger workflow link delivery checklist",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.55, {"scale": 1.04}], [1.0, {"scale": 1.0}]],
            "props": {
                "url": "instagram.com/@shyam.decode",
                "panel_kicker": "INSTANT AUTOMATION",
                "panel_title": "Comment: CLAUDE API KEY",
                "cta_btn": "TRIGGER DM",
                "rows": [
                    {"name": "Official Key Generator Link", "sub": "Instant browser portal access", "tag": "INCLUDED", "tag_bg": "#168A35"},
                    {"name": "Developer Mode Checklist PDF", "sub": "Step-by-step screenshots", "tag": "INCLUDED", "tag_bg": "#240806"},
                ],
                "result_pill": "AUTO-QUEUED TO YOUR INBOX",
            },
        },
        {
            "id": "s06_follow_gate",
            "start": sched[7]["end"],
            "end": total,  # 32.66 -> 35.02 (2.36s = 6.7% of reel, strictly <= 25%)
            "is_red": True,
            "eyebrow": "06 · FOLLOW GATE",
            "headline_lines": [
                {"text": "PEHLE FOLLOW", "accent_class": ""},
                {"text": "KAR LENA", "accent_class": "v4-accent-gold"},
            ],
            "component": "dynamic_cta",
            "intel_domain": "animated_typography",
            "intel_query": "follow gate comment keyword cta dm delivery animation",
            "camera_keys": [[0.0, {"scale": 1.0}], [0.96, {"scale": 1.06}, "cruise"], [1.0, {"scale": 1.06}]],
            "props": {
                "keyword": "CLAUDE",
                "dm_preview": "Follow @shyam.decode -> DM drops instantly!",
            },
        },
    ]

    cap_texts = [
        ("beat01_hook", '60 sec mein <span class="v4-cap-hi">saare Claude models FREE!</span>', "60 sec mein saare Claude models FREE!"),
        ("beat02_picker", 'Opus, Sonnet, Haiku — <span class="v4-cap-hi">har model FREE tag!</span>', "Opus, Sonnet, Haiku - har model FREE!"),
        ("beat03_apikey", 'Bas ek <span class="v4-cap-hi">API key</span> generate karo.', "Bas ek API key generate karo."),
        ("beat04_unlock", 'Key active — <span class="v4-cap-hi">saare models unlock!</span>', "Key active - saare models unlock!"),
        ("beat05_step1", 'Claude Troubleshooting -> <span class="v4-cap-hi">Developer Mode ON!</span>', "Troubleshooting -> Developer Mode ON!"),
        ("beat06_step2", '3rd Party Inference mein <span class="v4-cap-hi">API key paste karo!</span>', "3rd Party Inference mein key paste!"),
        ("beat07_cta_comment", 'Setup chahiye? Comment <span class="v4-cap-hi">CLAUDE API KEY!</span>', "Setup chahiye? Comment CLAUDE!"),
        ("beat08_cta_dm", 'Link + guide <span class="v4-cap-hi">DM kar dunga!</span>', "Link + guide DM kar dunga!"),
        ("beat09_follow_gate", 'Pehle <span class="v4-cap-hi">Follow kar lena!</span>', "Pehle Follow kar lena!"),
    ]
    captions = []
    for s_item, (_, ch_html, ch_plain) in zip(sched, cap_texts):
        captions.append({
            "id": s_item["id"],
            "start": s_item["start"],
            "end": s_item["end"],
            "html": ch_html,
            "plain_text": ch_plain,
        })

    sfx = [
        {"t": 0.08, "sfx": "impacts/08-editorial-slam.wav", "gain": -12},
        {"t": sched[1]["start"], "sfx": "transitions/01-whoosh-fast.wav", "gain": -15},
        {"t": sched[2]["start"], "sfx": "ui/12-soft-click.wav", "gain": -12},
        {"t": sched[4]["start"], "sfx": "suspense/16-tension-riser.wav", "gain": -14},
        {"t": sched[6]["start"], "sfx": "notifications/21-success-chime.wav", "gain": -12},
    ]
    return {
        "episode_id": "ep017_claude_models_v4",
        "title": "Benchmark C — Claude 18 Free Models Coding & Setup Tutorial",
        "duration": total,
        "fps": 30,
        "seed": 20260417,
        "scenes": scenes,
        "captions": captions,
        "sfx_events": sfx,
    }
