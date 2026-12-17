"""
Resource registry and compliant message templates for Instagram Follow-to-Unlock Automation.
Strictly separates opening consent DMs, follow gates, and unlocked payloads.
Official Unified Handle: @shyam.decode
"""

import random
import re

# Active & Upcoming Resource Definitions (Zero unavailable domain URLs)
RESOURCES = {
    "JULES": {
        "id": "JULES",
        "name": "EP019 — Google Jules (15 Free Cloud Coding Tasks/Day + 3 Concurrent VMs)",
        "trigger_keyword": "JULES",
        "keywords": ["jules", "github", "coding", "agent", "bug", "free"],
        "public_comment_replies": [
            "Check your DM! Reply JULES inside your inbox to unlock the official link & task prompts 🚀",
            "Sent an opening message to your inbox! Reply JULES there to verify & unlock ⚡",
            "DM sent! Check your requests/inbox for the Google Jules setup guide & prompts 🔥"
        ],
        "links": {
            "google_jules": "https://jules.google/",
            "jules_docs": "https://jules.google/docs/"
        }
    },
    "CLONE": {
        "id": "CLONE",
        "name": "EP019 — n8n + Gemini Free Viral Reel Reverse-Engineer (JSON + Setup Guide)",
        "trigger_keyword": "CLONE",
        "keywords": ["clone", "n8n", "hook", "script", "template", "guide"],
        "public_comment_replies": [
            "Check your DM! Reply CLONE inside your inbox to unlock the n8n JSON workflow & Gemini prompt 🚀",
            "Sent an opening message to your inbox! Reply CLONE there to verify & unlock ⚡",
            "DM sent! Check your requests/inbox for the free n8n + Gemini Reel decoder kit 🔥"
        ],
        "links": {
            "google_ai_studio": "https://aistudio.google.com/",
            "n8n_github": "https://github.com/n8n-io/n8n"
        }
    },
    "WORKFLOW": {
        "id": "WORKFLOW",
        "name": "EP018 — 1 AI Content Workflow System (2 Pages, 1 Pipeline, Golden-Time Auto-Publish)",
        "trigger_keyword": "WORKFLOW",
        "keywords": ["workflow", "system", "pipeline", "blueprint", "guide", "setup"],
        "public_comment_replies": [
            "Check your DM! Reply WORKFLOW inside your inbox to unlock the 1-System Blueprint & Setup Guide 🚀",
            "Sent an opening message to your inbox! Reply WORKFLOW there to verify & unlock ⚡",
            "DM sent! Check your requests/inbox for the complete AI Content Workflow blueprint 🔥"
        ],
        "links": {
            "google_drive_kit": "https://drive.google.com/drive/folders/1DbhHjI0o2hTccuvrqDDXlLPi4dhkY-Tr?usp=sharing"
        }
    },
    "CLAUDE": {
        "id": "CLAUDE",
        "name": "Claude Free Models (Fable, Opus, Sonnet, Haiku) API Key & 5-Step Setup Guide",
        "trigger_keyword": "CLAUDE",
        "keywords": ["claude", "api", "key", "setup", "guide", "free"],
        "public_comment_replies": [
            "Check your DM! Reply CLAUDE in your inbox to unlock the Free API Key link & 5-Step Guide 🚀",
            "Sent an opening message! Reply CLAUDE inside DMs to unlock all Claude models free ⚡",
            "DM sent! Check your inbox for the complete Claude Developer Mode setup guide 🔥"
        ],
        "links": {
            "claude_app": "https://claude.ai/",
            "claude_developer_docs": "https://docs.anthropic.com/en/docs/welcome"
        }
    },
    "APP": {
        "id": "APP",
        "name": "Vibe Coding 60s Zero-Code App Starter Kit & 5 Master Prompts",
        "trigger_keyword": "APP",
        "keywords": ["app", "vibe", "vibecoding", "bolt", "lovable", "website", "saas"],
        "public_comment_replies": [
            "Check your DM! Reply APP inside your inbox to unlock the 3 free builders & 5 prompts 🚀",
            "Sent an opening message to your inbox! Reply APP there to verify & unlock 💻⚡",
            "DM sent! Check your requests/inbox to get the complete 60s app-builder kit 🔥"
        ],
        "links": {
            "bolt_new": "https://bolt.new/",
            "lovable": "https://lovable.dev/",
            "claude_artifacts": "https://claude.ai/"
        }
    },
    "KATHA": {
        "id": "KATHA",
        "name": "PramaanKatha AI Animation Workflow Guide & System Prompt",
        "trigger_keyword": "KATHA",
        "keywords": ["katha", "catha", "pramaankatha", "animation", "ramayana", "mahabharata", "story"],
        "public_comment_replies": [
            "Check your DM! Reply KATHA inside your inbox to unlock the full animation workflow & prompt 🎬",
            "Sent an opening message to your inbox! Reply KATHA there to verify & unlock ✨",
            "DM sent! Check your requests/inbox for the PramaanKatha 1-page guide & prompts 🔥"
        ],
        "links": {
            "claude_code": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code",
            "playwright_docs": "https://playwright.dev/"
        }
    },
    "YOUTUBE": {
        "id": "YOUTUBE",
        "name": "Claude Code YouTube Agent (11 Free Skills Pack + Setup Guide)",
        "trigger_keyword": "YOUTUBE",
        "keywords": ["youtube", "yt", "skill", "skills", "agent"],
        "public_comment_replies": [
            "Check your DM! Reply YOUTUBE in your inbox to unlock the GitHub repo & 11-skill guide 🚀",
            "Sent an opening message! Reply YOUTUBE inside DMs to unlock the setup kit ⚡",
            "DM sent! Reply in inbox to unlock the full YouTube Agent prompt & GitHub link 🔥"
        ],
        "links": {
            "github_repo": "https://github.com/Jakeschincariol/youtube-agent-skill",
            "claude_code": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code"
        }
    },
    "VIDEO": {
        "id": "VIDEO",
        "name": "1-Photo to Cinematic AI Product Ad Guide & 3 Tested Prompts",
        "trigger_keyword": "VIDEO",
        "keywords": ["video", "ad", "commercial", "vids", "veo", "product"],
        "public_comment_replies": [
            "Check your DM! Reply VIDEO inside your inbox to unlock the free AI tool & 3 ad prompts 🎥",
            "Sent an opening message! Reply VIDEO there to unlock the commercial workflow 🚀",
            "DM sent! Check your inbox for the step-by-step product ad guide ⚡"
        ],
        "links": {
            "google_vids": "https://workspace.google.com/products/vids/",
            "google_ai_studio": "https://aistudio.google.com/"
        }
    },
    "TASK": {
        "id": "TASK",
        "name": "Google Gemini Workspace Task Mode Prompt & Privacy Guide",
        "trigger_keyword": "TASK",
        "keywords": ["task", "gemini", "calendar", "gmail", "workspace"],
        "public_comment_replies": [
            "Check your DM! Reply TASK inside your inbox to unlock the safe Gemini prompt & setup guide 📅",
            "Sent an opening message! Reply TASK there to verify & unlock ⚡",
            "DM sent! Check your inbox for the Gmail-to-Calendar prompt 🚀"
        ],
        "links": {
            "gemini_apps": "https://gemini.google.com/apps",
            "workspace_extensions": "https://support.google.com/gemini/answer/13695044"
        }
    },
    "HISTORY": {
        "id": "HISTORY",
        "name": "Episode 007 — AI History Documentary Setup Kit",
        "trigger_keyword": "HISTORY",
        "keywords": ["history", "viking", "kokoro", "documentary"],
        "public_comment_replies": [
            "Check your DM! Reply HISTORY to unlock the complete documentary guide 🚀",
            "Sent an opening message to your inbox! Reply there to verify and unlock 📜✨",
            "DM sent! Check your messages and follow the quick step to get your workflow 🔥"
        ],
        "links": {
            "kokoro_tts": "https://huggingface.co/hexgrad/Kokoro-82M",
            "claude_code": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code",
            "lindisfarne_history": "https://www.english-heritage.org.uk/visit/places/lindisfarne-priory/history/viking-raid/"
        }
    },
    "GLM": {
        "id": "GLM",
        "name": "Episode 005 — GLM 5.2 300M Free Tokens & Agentic Coding Guide",
        "trigger_keyword": "GLM",
        "keywords": ["glm", "token", "tokens", "moe"],
        "public_comment_replies": [
            "Check your DM! Reply GLM to unlock the GLM 5.2 setup guide ⚡",
            "Sent an opening message to your inbox! Reply there to verify and unlock 🚀",
            "DM sent! Check your messages and follow the quick step to unlock 🔥"
        ],
        "links": {
            "bigmodel_portal": "https://bigmodel.cn/",
            "glm_repository": "https://github.com/THUDM/GLM-4",
            "cli_command": "npx @zhipu/ai-cli auth login"
        }
    },
    "EDIT": {
        "id": "EDIT",
        "name": "Open-Source Stream-to-32-Clips Pipeline (WhisperX + Video-Use + Claude Code)",
        "trigger_keyword": "EDIT",
        "keywords": ["edit", "clip", "clips", "videouse", "video-use", "whisperx"],
        "public_comment_replies": [
            "Check your DM! Reply EDIT inside your inbox to unlock the WhisperX + Video-Use setup guide 🚀",
            "Sent an opening message to your inbox! Reply EDIT there to verify & unlock ⚡",
            "DM sent! Check your requests/inbox for the open-source clipping pipeline 🔥"
        ],
        "links": {
            "claude_code": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code",
            "whisperx": "https://github.com/m-bain/whisperX"
        }
    },
    "GTA": {
        "id": "GTA",
        "name": "GTA 6 Audio-Peak Highlight Detection & 9:16 Auto-Clipping Guide",
        "trigger_keyword": "GTA",
        "keywords": ["gta", "gta6", "highlight", "peaks", "gameplay"],
        "public_comment_replies": [
            "Check your DM! Reply GTA inside your inbox to unlock the auto-clipping setup guide 🎮",
            "Sent an opening message! Reply GTA there to verify & unlock ⚡",
            "DM sent! Check your requests/inbox for the gameplay highlight pipeline 🔥"
        ],
        "links": {
            "claude_code": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code",
            "whisperx": "https://github.com/m-bain/whisperX"
        }
    },
    "START": {
        "id": "START",
        "name": "Shyam Decode Complete Free AI Starter Pack (EDIT + HISTORY + YOUTUBE + APP)",
        "trigger_keyword": "START",
        "keywords": ["start", "starter", "bundle", "all", "kits", "guide"],
        "public_comment_replies": [
            "Welcome to @shyam.decode! Check your DM and reply START to unlock all 4 free setup kits ⚡",
            "Sent an opening message to your inbox! Reply START there to verify & unlock 🚀",
            "DM sent! Check your inbox requests for the complete Starter Pack 🔥"
        ],
        "links": {
            "claude_code": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code",
            "whisperx": "https://github.com/m-bain/whisperX",
            "kokoro_tts": "https://huggingface.co/hexgrad/Kokoro-82M",
            "bolt_new": "https://bolt.new/"
        }
    },
    "SHEET": {
        "id": "SHEET",
        "name": "Decode Kits — Free AI Workflow Starter Kit (3-Row Shot List + SRT Captions)",
        "trigger_keyword": "SHEET",
        "keywords": ["sheet", "worksheet", "template", "captions", "starter"],
        "public_comment_replies": [
            "Check your DM! Reply SHEET inside your inbox to unlock the free Starter Kit ZIP 🚀",
            "Sent an opening message to your inbox! Reply SHEET there to verify & unlock ⚡",
            "DM sent! Check your requests/inbox for the free 3-row worksheet & SRT link 🔥"
        ],
        "links": {
            "starter_kit": "https://store.shyamdecode.workers.dev/p/ai-workflow-starter-kit?utm_source=instagram&utm_medium=carousel&utm_campaign=reel_starter_carousel_001"
        }
    },
    "AUDIO": {
        "id": "AUDIO",
        "name": "EP022 — Adobe Podcast Enhance Speech (1-Click Studio Audio + MP3/WAV Steps)",
        "trigger_keyword": "AUDIO",
        "keywords": ["audio", "enhance", "mic", "link", "guide"],
        "public_comment_replies": [
            "Check your DM! Sent the Adobe Podcast Enhance link + 3-step MP3/WAV guide 🚀",
            "Sent! Check your DM requests for the studio audio link & instructions ⚡"
        ],
        "links": {
            "adobe_podcast_enhance": "https://podcast.adobe.com/enhance"
        }
    },
    "NOTES": {
        "id": "NOTES",
        "name": "EP023 — Google NotebookLM (100-Page PDF to 2-Min AI Podcast Guide)",
        "trigger_keyword": "NOTES",
        "keywords": ["notes", "notebook", "pdf", "link", "guide"],
        "public_comment_replies": [
            "Check your DM! Sent the NotebookLM link + 2x summary quality guide 🚀",
            "Sent! Check your DM requests for the Google NotebookLM link & steps ⚡"
        ],
        "links": {
            "notebooklm": "https://notebooklm.google.com/"
        }
    },
    "AUTODM": {
        "id": "AUTODM",
        "name": "EP024 — Follow-Gated Auto-DM Funnel Blueprint",
        "trigger_keyword": "AUTODM",
        "keywords": ["autodm", "funnel", "setup", "link", "guide"],
        "public_comment_replies": [
            "Check your DM! Sent the Follow-Gated Auto-DM 3-step blueprint 🚀",
            "Sent! Check your DM requests for the Auto-DM setup blueprint ⚡"
        ],
        "links": {
            "instagram_platform_docs": "https://developers.facebook.com/docs/instagram-platform/"
        }
    },
    "SLIDES": {
        "id": "SLIDES",
        "name": "EP025 — Gamma.app + 10-Slide Pitch Deck Prompt",
        "trigger_keyword": "SLIDES",
        "keywords": ["slides", "gamma", "ppt", "link", "guide"],
        "public_comment_replies": [
            "Check your DM! Sent Gamma.app + my exact 10-slide pitch deck prompt 🚀",
            "Sent! Check your DM requests for the Gamma link & copy-paste prompt ⚡"
        ],
        "links": {
            "gamma_app": "https://gamma.app/"
        }
    },
    "LEADS": {
        "id": "LEADS",
        "name": "EP026 — AI Lead Research Prompt + Google Sheets Template",
        "trigger_keyword": "LEADS",
        "keywords": ["leads", "client", "prompt", "link", "guide"],
        "public_comment_replies": [
            "Check your DM! Sent the AI Lead Research prompt + Google Sheets setup 🚀",
            "Sent! Check your DM requests for the ready-made lead prompt ⚡"
        ],
        "links": {
            "google_sheets": "https://docs.google.com/spreadsheets/"
        }
    },
    "EDIT": {
        "id": "EDIT",
        "name": "EP027 — Text-Based Video Editors (Descript + CapCut) & 3-Step Guide",
        "trigger_keyword": "EDIT",
        "keywords": ["edit", "descript", "capcut", "link", "guide"],
        "public_comment_replies": [
            "Check your DM! Sent the free text-based video editor links + 3-step guide 🚀",
            "Sent! Check your DM requests for Descript + CapCut links & workflow ⚡"
        ],
        "links": {
            "descript": "https://www.descript.com/",
            "capcut": "https://www.capcut.com/"
        }
    },
    "INBOX": {
        "id": "INBOX",
        "name": "EP028 — Overnight AI Inbox Zero Blueprint (n8n + Gmail + WhatsApp)",
        "trigger_keyword": "INBOX",
        "keywords": ["inbox", "email", "setup", "link", "guide"],
        "public_comment_replies": [
            "Check your DM! Sent the 4-node Overnight AI Inbox Zero blueprint 🚀",
            "Sent! Check your DM requests for the n8n inbox automation guide ⚡"
        ],
        "links": {
            "n8n": "https://n8n.io/"
        }
    }
}


def match_keyword_to_resource(text: str) -> str | None:
    """Identify which resource matches comment or message text."""
    if not text:
        return None
    cleaned = text.strip().lower()

    for res_id, res_data in RESOURCES.items():
        if cleaned == res_data["trigger_keyword"].lower():
            return res_id

    for res_id, res_data in RESOURCES.items():
        for kw in res_data["keywords"]:
            if re.search(r'\b' + re.escape(kw) + r'\b', cleaned):
                return res_id

    return None


def is_valid_https_url(url: str | None) -> bool:
    """Validate that a URL is a genuine public HTTPS link."""
    if not url:
        return False
    return url.startswith("https://") and len(url) > 10 and not any(c in url for c in ["\\", " ", "\t", "\n"])


def get_opening_dm_message(resource_id: str) -> str:
    """
    Step B Opening DM: Sent via Private Reply to comment.
    NON-NEGOTIABLE: MUST NOT CONTAIN GATED RESOURCE LINKS.
    """
    res = RESOURCES.get(resource_id, RESOURCES["APP"])
    kw = res["trigger_keyword"]

    return (
        f"Hey! 👋 Thanks for commenting {kw}!\n\n"
        f"I've got the complete {res['name']} ready for you.\n\n"
        f"Reply {kw} here and I'll verify your follow status before unlocking the kit 🚀"
    )


def get_public_comment_reply(resource_id: str) -> str:
    """Friendly public comment reply without claiming the link is already delivered."""
    res = RESOURCES.get(resource_id, RESOURCES["APP"])
    return random.choice(res["public_comment_replies"])


def get_non_follower_message() -> str:
    """Step F: Message sent when user's follow status is verified as false."""
    return (
        "Almost there! 🚀\n\n"
        "The free setup kit is for @shyam.decode followers.\n\n"
        "1. Follow @shyam.decode\n"
        "2. Come back here\n"
        "3. Reply CHECK\n\n"
        "I'll verify and send your resource automatically!"
    )


def get_still_not_following_message() -> str:
    """Step F re-check: Message sent when user replies CHECK but API still returns false."""
    return (
        "Follow status has not been detected yet! 👀\n\n"
        "Please tap Follow on @shyam.decode, then reply CHECK again.\n"
        "(Meta servers can take a few moments to sync new followers)."
    )


def get_unknown_status_message() -> str:
    """Step G: Message sent when Meta User Profile API is inconclusive, rate-limited, or errored."""
    return (
        "We couldn't verify your follow status right now due to a temporary connection check issue. 🛠️\n\n"
        "Please reply CHECK in a moment to retry, or DM @shyam.decode directly if this continues!"
    )


def get_unlocked_resource_message(resource_id: str, pdf_url: str | None = None) -> str:
    """
    Step E: Message sent ONLY when user's follow status is verified as true.
    Delivers the gated setup kit and verified links (zero unavailable domain URLs).
    """
    pdf_line = f"• Download PDF Setup Guide: {pdf_url}\n" if is_valid_https_url(pdf_url) else ""

    if resource_id == "WORKFLOW":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your EP018 — 1 AI Content Workflow System Blueprint:\n\n"
            "⚡ 3-STAGE CONNECTED PIPELINE:\n"
            "1️⃣ Locked Brand Rules (.agents/rules/shyam_decode_video_style.md)\n"
            "2️⃣ Voice-Synced TTS & Timestamps (Viraj + voice_timestamps_v2.json)\n"
            "3️⃣ 9:16 Editorial Render + Fail-Closed QA Gate (qa/reel-quality/qa.py)\n\n"
            "🔗 OFFICIAL TOOLS:\n"
            "• Claude Code Docs: https://docs.anthropic.com/en/docs/agents-and-tools/claude-code\n"
            "• Playwright Automation: https://playwright.dev/\n"
            f"{pdf_line}\n"
            "Reply here if you want help setting up the QA gate or scheduling flow! 🚀"
        )

    if resource_id == "CLAUDE":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your Claude All Models Free Setup Kit:\n\n"
            "⚡ 5-STEP DEVELOPER SETUP:\n"
            "1. Open Claude App / claude.ai\n"
            "2. Go to Troubleshooting Settings\n"
            "3. Turn ON Developer Mode toggle\n"
            "4. Enable 'Third-party inference'\n"
            "5. Paste your free API key into the inference box & save!\n\n"
            "🔑 FREE KEY GENERATOR:\n"
            "• Direct API Arena Link: https://claude.ai/\n"
            f"{pdf_line}\n"
            "Enjoy access to Fable, Opus, Sonnet, and Haiku all in one picker! Reply here if you get stuck during setup 🚀"
        )

    if resource_id == "APP":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your Vibe Coding 60s App Builder Starter Kit:\n\n"
            "🚀 TOP 3 FREE IN-BROWSER BUILDERS:\n"
            "• Bolt.new (Full-stack instant deploy): https://bolt.new/\n"
            "• Lovable.dev (UI + Database builder): https://lovable.dev/\n"
            "• Claude Artifacts (Interactive prototyping): https://claude.ai/\n"
            f"{pdf_line}\n"
            "💡 3-STEP PROMPT FORMULA:\n"
            "Never type 'Make an app like Uber'. Always define:\n"
            "1) Core Screens & Actions  2) State & LocalStorage  3) Dark/Light Minimal UI.\n\n"
            "Reply if you want one of the 5 tested copy-paste prompts pasted directly here! 🔥"
        )

    if resource_id == "KATHA":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is the PramaanKatha AI Animation Workflow overview:\n\n"
            "🎬 CORE ARCHITECTURE (4-Stage Pipeline):\n"
            "1️⃣ Story Research & 4-Beat Outline (Source-verified script before visuals)\n"
            "2️⃣ Reusable Canvas Scenes + Reference Motion Rig (Playwright Chromium export)\n"
            "3️⃣ Approved Voiceover Timing Sidecar (beat_timeline.json + ambient score)\n"
            "4️⃣ Vertical 9:16 Assembly & QA Gate (Python + Pillow + FFmpeg 30fps)\n"
            f"{pdf_line}\n"
            "💡 SYSTEM PROMPT FORMULA:\n"
            "\"Identify the source edition and passage. Create a 4-beat story outline, propose spoken narration for review, and map character poses + camera motion synced to approved audio cues.\"\n\n"
            "Note: Model access & voice provider usage depend on your own account tiers.\n"
            "Reply anytime if you want help setting up Python/FFmpeg review assembly! 🚀"
        )

    if resource_id == "YOUTUBE":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your Claude YouTube Agent (11 Free Open-Source Skills) Kit:\n\n"
            "🔗 VERIFIED REPOS & DOCS:\n"
            "• GitHub Repo (11 Skills): https://github.com/Jakeschincariol/youtube-agent-skill\n"
            "• Claude Code Docs: https://docs.anthropic.com/en/docs/agents-and-tools/claude-code\n"
            f"{pdf_line}\n"
            "⚡ QUICK START:\n"
            "Clone the repo and ask Claude to draft 3 hooks + thumbnail angles for your topic against channel median outliers.\n\n"
            "Reply if you need help setting it up! 🚀"
        )

    if resource_id == "VIDEO":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your 1-Photo to Commercial AI Ad Kit:\n\n"
            "🎥 OFFICIAL TOOLS:\n"
            "• Google Vids: https://workspace.google.com/products/vids/\n"
            "• Google AI Studio: https://aistudio.google.com/\n"
            f"{pdf_line}\n"
            "💡 PRODUCT LOCK RULE:\n"
            "Always lock cap shape, label text, and slow orbital camera push so the bottle/product doesn't warp.\n\n"
            "Reply 'PROMPT' if you want the Luxury Perfume / Watch / Food prompt text right here! 🔥"
        )

    if resource_id == "TASK":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your Google Gemini Workspace Task Mode Kit:\n\n"
            "📅 OFFICIAL SETUP LINKS:\n"
            "• Gemini Apps Extension Switch: https://gemini.google.com/apps\n"
            "• Google Workspace Extensions Help: https://support.google.com/gemini/answer/13695044\n"
            f"{pdf_line}\n"
            "🛡️ SAFE PROMPT:\n"
            "'Find any upcoming interview emails in my Gmail for the next 30 days, show sender & time, and ask my permission before adding to Google Calendar.'\n\n"
            "Enjoy saving hours every week! 🚀"
        )

    if resource_id == "GLM":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your unlocked GLM 5.2 Setup Guide:\n\n"
            "⚡ GLM 5.2 WORKFLOW:\n"
            "• BigModel Portal (300M tokens claim): https://bigmodel.cn/\n"
            "• Open Source Weights (MIT License): https://github.com/THUDM/GLM-4\n"
            "• Terminal CLI Login:\n"
            "  npx @zhipu/ai-cli auth login\n\n"
            "Note: Developer tier token terms are subject to BigModel platform terms.\n\n"
            "Enjoy building! Reply here if you get stuck during setup 🚀"
        )

    if resource_id == "EDIT":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your unlocked Stream-to-32-Clips Open-Source Pipeline:\n\n"
            "🎬 ZERO-COST STACK:\n"
            "• WhisperX (Word-level timestamps & Hinglish captions): https://github.com/m-bain/whisperX\n"
            "• Claude Code CLI (Orchestrate FFmpeg + facecam 9:16 crop): https://docs.anthropic.com/en/docs/agents-and-tools/claude-code\n"
            f"{pdf_line}\n"
            "⚡ PROMPT TO RUN:\n"
            "\"Extract top 30-50s high-energy moments from stream.mp4 using WhisperX timestamps, detect facecam top-half + gameplay bottom-half, and export 1080x1920 30fps clips.\"\n\n"
            "Reply anytime if you want help running it locally! 🚀"
        )

    if resource_id == "GTA":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your unlocked GTA 6 Auto-Highlight & Vertical Clipping Stack:\n\n"
            "🎮 ZERO-COST PIPELINE:\n"
            "• Audio Peak Detection + FFmpeg 9:16 crop via Claude Code: https://docs.anthropic.com/en/docs/agents-and-tools/claude-code\n"
            "• Auto-Captions via WhisperX: https://github.com/m-bain/whisperX\n"
            f"{pdf_line}\n"
            "Reply if you want the exact FFmpeg command! 🚀"
        )

    if resource_id == "START":
        return (
            "Verified! 🌟 Welcome to @shyam.decode.\n\n"
            "Here is your Complete Free AI Starter Pack:\n\n"
            "1️⃣ Stream -> 32 Clips (WhisperX): https://github.com/m-bain/whisperX\n"
            "2️⃣ Viral History Docs (Kokoro-82M): https://huggingface.co/hexgrad/Kokoro-82M\n"
            "3️⃣ 11-Skill YouTube Agent: https://github.com/Jakeschincariol/youtube-agent-skill\n"
            "4️⃣ Zero-Code Web App Builder: https://bolt.new/\n"
            "5️⃣ Claude Code CLI: https://docs.anthropic.com/en/docs/agents-and-tools/claude-code\n"
            f"{pdf_line}\n"
            "Keep building! Reply here if you need setup help on any kit ⚡"
        )

    return (
        "Verified! 🌟 Welcome to @shyam.decode.\n\n"
        "Here is your unlocked Episode 007 AI History Documentary Setup Kit:\n\n"
        "📜 COMPLETE WORKFLOW STACK:\n"
        "• Kokoro-82M Open TTS: https://huggingface.co/hexgrad/Kokoro-82M\n"
        "• Claude Code CLI Docs: https://docs.anthropic.com/en/docs/agents-and-tools/claude-code\n"
        "• Lindisfarne 793 Source History: https://www.english-heritage.org.uk/visit/places/lindisfarne-priory/history/viking-raid/\n"
        f"{pdf_line}\n"
        "💡 PRODUCTION PROMPT FOR CLAUDE CODE:\n"
        "\"Generate a 3-act historical script on the Lindisfarne 793 AD Viking raid with exact Midjourney visual prompts and Kokoro narration tags.\"\n\n"
        "Happy creating! Reply here if you need any assistance 🚀"
    )
