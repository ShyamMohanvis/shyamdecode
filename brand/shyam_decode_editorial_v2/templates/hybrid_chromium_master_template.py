"""
EP019: n8n + Gemini Free — Viral Reel Reverse-Engineer (CLONE)
HYBRID C -> A -> B CHROMIUM MOTION MASTER (V2.2)
Synced 1:1 to voice_timestamps.json (44.60s @ 1080x1920, 30fps, bt709)
"""

import json
import os
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[3]))
EP_DIR = ROOT / "episodes" / "ep019-n8n-viral-clone"
OUT_DIR = EP_DIR / "outputs"
QA_DIR = EP_DIR / "qa_stills_hybrid"
AUDIO_WAV = EP_DIR / "audio" / "ep019_master_voice.wav"
TS_JSON = EP_DIR / "audio" / "voice_timestamps.json"
LOGO_PATH = ROOT / "ai-reels-studio" / "assets" / "Shyam_Decoded_Professional_Brand_Kit_V1" / "Shyam_Decoded_Brand_Kit" / "02_PROFILE" / "profile_dark_1024.png"

OUT_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

TS_DATA = json.loads(TS_JSON.read_text(encoding="utf-8"))
DURATION = TS_DATA["total_duration"]
FPS = 30
TOTAL_FRAMES = int(round(DURATION * FPS))
CHUNKS = TS_DATA["chunks"]

OUT_MP4 = OUT_DIR / "ep019_n8n_clone_voice_master.mp4"
QA_SHEET = OUT_DIR / "ep019_voice_qa_sheet.png"

LOGO_URI = LOGO_PATH.as_uri() if LOGO_PATH.exists() else ""

HTML_DOC = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1080px; height: 1920px; overflow: hidden;
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
  -webkit-font-smoothing: antialiased;
  background: #0B0E15; color: #F8FAFC;
}}
.scene {{ position: absolute; inset: 0; display: none; overflow: hidden; }}
.scene.active {{ display: block; }}

/* Shared Eyebrow, Headline, Subtitle Pill, 3-Stage Footer */
.eyebrow {{
  position: absolute; top: 102px; left: 50%; transform: translateX(-50%);
  padding: 9px 24px; border-radius: 999px; font-size: 22px; font-weight: 800;
  letter-spacing: 1.5px; white-space: nowrap; z-index: 40;
}}
.headline {{
  position: absolute; top: 174px; left: 60px; right: 60px; text-align: center;
  font-family: 'Arial Black', sans-serif; font-size: 54px; font-weight: 900;
  line-height: 1.15; z-index: 40;
}}
.sub-pill {{
  position: absolute; left: 60px; right: 60px; top: 1528px; height: 104px;
  border-radius: 22px; background: rgba(16, 12, 12, 0.94);
  border: 2px solid #F5B82E;
  display: flex; align-items: center; justify-content: center;
  font-size: 34px; font-weight: 800; color: #F8E8BF;
  box-shadow: 0 18px 40px rgba(0,0,0,0.45); z-index: 60;
}}
.sub-pill .hi {{ color: #F5B82E; margin: 0 8px; }}
.footer {{
  position: absolute; top: 1720px; left: 0; right: 0; height: 100px; z-index: 60;
}}
.rail-track {{
  position: absolute; top: 28px; left: 220px; right: 220px; height: 4px;
  background: rgba(255,255,255,0.22); border-radius: 4px;
}}
.rail-fill {{
  position: absolute; top: 28px; left: 220px; height: 4px;
  background: #F5B82E; border-radius: 4px;
}}
.stage-lbl {{
  position: absolute; top: 0; transform: translateX(-50%);
  font-size: 19px; font-weight: 800; letter-spacing: 1px;
}}
.stage-dot {{
  position: absolute; top: 21px; width: 18px; height: 18px; border-radius: 50%;
  transform: translateX(-50%);
}}
.handle {{
  position: absolute; top: 56px; width: 100%; text-align: center;
  font-size: 20px; font-weight: 700; opacity: 0.78;
}}

/* BEAT 0: Style C Kinetic Slam Hook (3:4 Safe Frame-0) */
.s0-bg {{ background: radial-gradient(circle at 50% 42%, #D41C14 0%, #7C0503 75%); }}
.s0-wrap {{
  position: absolute; top: 390px; left: 95px; right: 95px; text-align: center;
}}
.s0-big {{
  font-family: 'Arial Black', sans-serif; font-size: 120px; font-weight: 900;
  line-height: 0.96; color: #FFF8EC; letter-spacing: -2px;
  text-shadow: 0 16px 36px rgba(0,0,0,0.4);
}}
.s0-hl {{
  display: inline-block; margin-top: 22px; padding: 10px 30px; border-radius: 18px;
  background: #F5B82E; color: #240806; font-family: 'Arial Black', sans-serif;
  font-size: 64px; font-weight: 900; box-shadow: 0 18px 36px rgba(0,0,0,0.35);
}}
.s0-price-card {{
  margin: 48px auto 0; width: 780px; padding: 34px; border-radius: 26px;
  background: rgba(248, 238, 206, 0.98); border: 4px solid #F5B82E;
  color: #240806; box-shadow: 0 30px 60px rgba(0,0,0,0.45);
}}
.s0-price-old {{ font-size: 32px; font-weight: 800; color: #AE0805; text-decoration: line-through; }}
.s0-price-new {{ font-family: 'Arial Black', sans-serif; font-size: 96px; font-weight: 900; color: #180604; margin: 6px 0; }}
.s0-price-sub {{ font-size: 28px; font-weight: 800; color: #AE0805; }}

/* BEAT 1: Style A SaaS 3D UI Motion */
.s1-bg {{
  background: radial-gradient(circle at 50% 35%, #1E2538 0%, #0B0E15 72%);
  perspective: 1400px;
}}
.grid-overlay {{
  position: absolute; inset: 0;
  background-image: linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
  background-size: 56px 56px;
}}
.window-3d {{
  position: absolute; top: 430px; left: 80px; width: 920px;
  background: rgba(20, 25, 36, 0.9); backdrop-filter: blur(18px);
  border: 1.5px solid rgba(255,255,255,0.16); border-radius: 28px; padding: 32px;
  box-shadow: 0 40px 90px rgba(0,0,0,0.65); transform-style: preserve-3d;
}}
.win-bar {{
  display: flex; align-items: center; gap: 10px; padding-bottom: 16px;
  border-bottom: 1px solid rgba(255,255,255,0.08); margin-bottom: 24px;
}}
.dot {{ width: 14px; height: 14px; border-radius: 50%; }}
.win-title {{ margin-left: 10px; font-size: 20px; font-weight: 700; color: #94A3B8; letter-spacing: 1px; }}
.nodes-row {{ position: relative; display: flex; justify-content: space-between; margin: 16px 0 32px; }}
.node-card {{
  width: 248px; padding: 20px; border-radius: 20px;
  background: rgba(30, 38, 54, 0.95); border: 2px solid rgba(148,163,184,0.3); z-index: 2;
}}
.node-card.active {{ border-color: #F5B82E; box-shadow: 0 0 34px rgba(245,184,46,0.35); }}
.node-card.done {{ border-color: #18A957; box-shadow: 0 0 34px rgba(24,169,87,0.35); }}
.node-tag {{ font-size: 16px; font-weight: 800; color: #F5B82E; margin-bottom: 4px; }}
.node-name {{ font-size: 24px; font-weight: 800; color: #FFF; }}
.sheet-box {{
  background: rgba(12, 16, 24, 0.92); border: 1.5px solid rgba(24,169,87,0.5);
  border-radius: 20px; padding: 22px;
}}
.sheet-hdr {{ font-size: 20px; font-weight: 800; color: #18A957; margin-bottom: 14px; }}
.s-row {{
  display: flex; justify-content: space-between; padding: 16px 18px; border-radius: 14px;
  margin-bottom: 10px; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08);
  font-size: 22px; font-weight: 700;
}}
.s-row .k {{ color: #F5B82E; }}

/* BEAT 2: Style B Infinite Mind-Map (Cost Diverging) */
.s2-bg {{ background: #090B10; }}
.dot-world {{
  position: absolute; inset: -600px;
  background-image: radial-gradient(rgba(245,184,46,0.18) 1.5px, transparent 1.5px);
  background-size: 46px 46px;
}}
.b2-world {{ position: absolute; left: 0; top: 0; width: 2200px; height: 2200px; transform-origin: 0 0; }}
.b2-node {{
  position: absolute; transform: translate(-50%, -50%); text-align: center;
  padding: 26px 36px; border-radius: 24px;
}}

/* BEAT 3: Style A+B Camera-Gliding 3-Node n8n Graph */
.s3-bg {{ background: radial-gradient(circle at 50% 45%, #F8E8BF 0%, #ECD794 75%); color: #240806; }}
.b3-world {{ position: absolute; left: 0; top: 0; width: 2400px; height: 2200px; transform-origin: 0 0; }}
.b3-card {{
  position: absolute; width: 520px; padding: 30px; border-radius: 26px;
  background: #FBF4DE; border: 4px solid #240806;
  box-shadow: 0 24px 50px rgba(36, 8, 6, 0.16); transform: translate(-50%, -50%);
}}
.b3-num {{
  display: inline-block; padding: 6px 16px; border-radius: 12px; font-size: 20px;
  font-weight: 900; color: #FFF; margin-bottom: 12px;
}}
.b3-title {{ font-family: 'Arial Black', sans-serif; font-size: 36px; color: #240806; }}
.b3-desc {{ font-size: 24px; font-weight: 700; color: #5E4039; margin-top: 8px; }}

/* BEAT 4: Style C+A Honest Rule */
.s4-bg {{ background: radial-gradient(circle at 50% 40%, #171B26 0%, #090B10 75%); }}
.b4-card {{
  position: absolute; left: 96px; right: 96px; padding: 34px; border-radius: 26px;
  backdrop-filter: blur(12px);
}}

/* BEAT 5: Style C+A CTA Spotlight */
.s5-bg {{ background: radial-gradient(circle at 50% 40%, #C8120C 0%, #7C0503 75%); }}
.cta-box {{
  position: absolute; left: 96px; right: 96px; background: #F8EECE;
  border: 4px solid #F5B82E; border-radius: 26px; padding: 28px; color: #240806;
  box-shadow: 0 28px 60px rgba(0,0,0,0.45);
}}
.typing-bar {{
  display: flex; align-items: center; gap: 16px; margin-top: 16px;
}}
.typing-input {{
  flex: 1; height: 92px; border-radius: 18px; background: #FFF; border: 3px solid #240806;
  display: flex; align-items: center; padding: 0 26px; font-size: 40px; font-weight: 900; color: #240806;
}}
.post-btn {{
  width: 190px; height: 92px; border-radius: 18px; display: flex; align-items: center;
  justify-content: center; font-size: 32px; font-weight: 900;
}}
</style>
</head>
<body>

<!-- SCENE 0: Hook (Style C Kinetic Slam) -->
<div class="scene s0-bg" id="s0">
  <div class="eyebrow" style="background:#240806;border:2px solid #F5B82E;color:#F5B82E;">01 · FREE AI AGENT</div>
  <div class="s0-wrap" id="s0wrap">
    <div class="s0-big">60 SEC</div>
    <div class="s0-hl">VIRAL DECODE</div>
    <div class="s0-price-card">
      <div class="s0-price-old">PAID TOOLS: Rs 4,000 / mo</div>
      <div class="s0-price-new">Rs 0 FREE</div>
      <div class="s0-price-sub">1 REEL LINK  →  FULL SCRIPT</div>
    </div>
  </div>
</div>

<!-- SCENE 1: Proof (Style A SaaS 3D UI) -->
<div class="scene s1-bg" id="s1">
  <div class="grid-overlay"></div>
  <div class="eyebrow" style="background:rgba(245,184,46,0.14);border:1.5px solid #F5B82E;color:#F5B82E;">02 · INSTANT PROOF</div>
  <div class="headline" style="color:#F8FAFC;">1 LINK IN →<br/><span style="color:#F5B82E">SCRIPT IN 10 SEC</span></div>
  <div class="window-3d" id="s1win">
    <div class="win-bar">
      <div class="dot" style="background:#EF4444"></div>
      <div class="dot" style="background:#F59E0B"></div>
      <div class="dot" style="background:#10B981"></div>
      <div class="win-title">N8N + GEMINI · LIVE WORKFLOW</div>
    </div>
    <div class="nodes-row">
      <svg style="position:absolute;left:0;top:36px;width:100%;height:60px;z-index:1;" viewBox="0 0 856 60">
        <path d="M 248 30 L 304 30" stroke="rgba(255,255,255,0.22)" stroke-width="4" fill="none"/>
        <path d="M 552 30 L 608 30" stroke="rgba(255,255,255,0.22)" stroke-width="4" fill="none"/>
        <circle id="s1pkt1" cx="248" cy="30" r="8" fill="#F5B82E" opacity="0"/>
        <circle id="s1pkt2" cx="552" cy="30" r="8" fill="#18A957" opacity="0"/>
      </svg>
      <div class="node-card" id="s1n1"><div class="node-tag">01 INPUT</div><div class="node-name">Reel Link</div></div>
      <div class="node-card" id="s1n2"><div class="node-tag">02 AI FREE</div><div class="node-name">Gemini 2.5</div></div>
      <div class="node-card" id="s1n3"><div class="node-tag">03 OUTPUT</div><div class="node-name">Google Sheet</div></div>
    </div>
    <div class="sheet-box">
      <div class="sheet-hdr">GOOGLE SHEETS · AUTO-POPULATED</div>
      <div class="s-row" id="s1r1"><span class="k">0-3s HOOK</span><span>Cost-Shock Opener Detected</span></div>
      <div class="s-row" id="s1r2"><span class="k">PACING</span><span>6 Beats • Interrupt @ 11s</span></div>
      <div class="s-row" id="s1r3"><span class="k">NEW SCRIPT</span><span>Original 45s Hinglish Draft</span></div>
    </div>
  </div>
</div>

<!-- SCENE 2: Headfake (Style B Infinite Mind-Map) -->
<div class="scene s2-bg" id="s2">
  <div class="eyebrow" style="background:#141821;border:1.5px solid #F5B82E;color:#F5B82E;">03 · COST SHOCK</div>
  <div class="headline" style="color:#F8FAFC;">STOP PAYING<br/><span style="color:#F5B82E">RS 4,000 / MONTH</span></div>
  <div class="b2-world" id="s2world">
    <div class="dot-world"></div>
    <svg width="2200" height="2200" style="position:absolute;inset:0;">
      <path id="s2p1" d="M 600 950 C 600 650, 320 650, 320 420" stroke="#EF4444" stroke-width="6" stroke-dasharray="14 10" fill="none"/>
      <path id="s2p2" d="M 600 950 C 600 650, 940 650, 940 420" stroke="#22C55E" stroke-width="8" fill="none" stroke-dasharray="900" stroke-dashoffset="900"/>
    </svg>
    <div class="b2-node" style="left:600px;top:980px;background:#F8EECE;color:#240806;border:3px solid #F5B82E;">
      <div style="font-size:28px;font-weight:900;">SAME VIRAL OUTPUT</div>
    </div>
    <div class="b2-node" style="left:320px;top:380px;background:rgba(120,24,24,0.65);border:3px solid #EF4444;">
      <div style="font-size:28px;font-weight:900;color:#FCA5A5;">[X] PAID SAAS</div>
      <div style="font-size:22px;font-weight:700;color:#FFF;margin-top:4px;">Rs 4,000 / month</div>
    </div>
    <div class="b2-node" style="left:940px;top:380px;background:rgba(16,80,45,0.75);border:3px solid #22C55E;">
      <div style="font-size:28px;font-weight:900;color:#86EFAC;">[OK] N8N + GEMINI</div>
      <div style="font-size:22px;font-weight:700;color:#FFF;margin-top:4px;">Rs 0 FREE FOREVER</div>
    </div>
  </div>
</div>

<!-- SCENE 3: 3-Node System (Style A+B Camera Glide) -->
<div class="scene s3-bg" id="s3">
  <div class="eyebrow" style="background:#AE0805;border:2px solid #AE0805;color:#F8E8BF;">04 · 3-NODE SYSTEM</div>
  <div class="headline" style="color:#240806;">1 JSON IMPORT.<br/><span style="color:#AE0805">RUNS FOREVER.</span></div>
  <div class="b3-world" id="s3world">
    <svg width="2400" height="2200" style="position:absolute;inset:0;">
      <path id="s3p1" d="M 550 560 C 550 760, 1050 680, 1050 900" stroke="#AE0805" stroke-width="8" fill="none" stroke-dasharray="1000" stroke-dashoffset="1000"/>
      <path id="s3p2" d="M 1050 900 C 1050 1120, 1550 1040, 1550 1260" stroke="#18A957" stroke-width="8" fill="none" stroke-dasharray="1000" stroke-dashoffset="1000"/>
    </svg>
    <div class="b3-card" style="left:550px;top:520px;">
      <div class="b3-num" style="background:#AE0805;">NODE 01</div>
      <div class="b3-title">REEL LINK INPUT</div>
      <div class="b3-desc">Paste trending URL + notes</div>
    </div>
    <div class="b3-card" style="left:1050px;top:900px;">
      <div class="b3-num" style="background:#1D4ED8;">NODE 02</div>
      <div class="b3-title">GEMINI FREE API</div>
      <div class="b3-desc">Extracts hook & pacing beats</div>
    </div>
    <div class="b3-card" style="left:1550px;top:1280px;">
      <div class="b3-num" style="background:#18A957;">NODE 03</div>
      <div class="b3-title">GOOGLE SHEETS</div>
      <div class="b3-desc">Saves original Hinglish script</div>
    </div>
  </div>
</div>

<!-- SCENE 4: Honest Rule (Style C+A) -->
<div class="scene s4-bg" id="s4">
  <div class="eyebrow" style="background:#141821;border:1.5px solid #F5B82E;color:#F5B82E;">05 · HONEST RULE</div>
  <div class="headline" style="color:#F8FAFC;">LEARN STRUCTURE.<br/><span style="color:#F5B82E">NEVER COPY.</span></div>
  <div class="b4-card" id="s4c1" style="top:450px;background:rgba(18,52,34,0.65);border:3px solid #22C55E;">
    <div style="font-size:34px;font-weight:900;color:#86EFAC;margin-bottom:14px;">[OK] DECODE THE FRAMEWORK</div>
    <div style="font-size:26px;font-weight:700;color:#F8FAFC;line-height:1.45;">Extract 0-3s hook timing, visual pattern interrupts & write YOUR OWN script.</div>
  </div>
  <div class="b4-card" id="s4c2" style="top:820px;background:rgba(70,20,24,0.65);border:3px solid #EF4444;">
    <div style="font-size:34px;font-weight:900;color:#FCA5A5;margin-bottom:14px;">[X] DO NOT BLINDLY COPY</div>
    <div style="font-size:26px;font-weight:700;color:#F8FAFC;line-height:1.45;">Copy-paste scripts flop on retention and trigger Gemini daily free limits.</div>
  </div>
</div>

<!-- SCENE 5: CTA Spotlight (Style C+A) -->
<div class="scene s5-bg" id="s5">
  <div class="eyebrow" style="background:#240806;border:2px solid #F5B82E;color:#F5B82E;">06 · GET THE KIT</div>
  <div class="headline" style="color:#FFF8EC;">COMMENT <span style="color:#F5B82E">"CLONE"</span><br/>FOR N8N + PROMPT</div>
  <div class="cta-box" style="top:415px;">
    <div style="font-size:24px;font-weight:800;color:#AE0805;text-align:center;">STEP 1 · COMMENT BELOW</div>
    <div class="typing-bar">
      <div class="typing-input" id="s5typed">CLONE|</div>
      <div class="post-btn" id="s5btn" style="background:#AE0805;color:#FFF;">POST</div>
    </div>
  </div>
  <div class="cta-box" style="top:735px;text-align:center;">
    {"<img src='" + LOGO_URI + "' style='width:110px;height:110px;border-radius:50%;margin-bottom:12px;'/>" if LOGO_URI else ""}
    <div style="font-size:34px;font-weight:900;color:#240806;">@shyam.decode</div>
    <div style="margin:18px auto;padding:22px;border-radius:18px;background:#AE0805;color:#FFF;font-size:32px;font-weight:900;">FOLLOW @SHYAM.DECODE</div>
    <div style="padding:18px;border-radius:16px;background:#1A0D0B;color:#F8E8BF;font-size:24px;font-weight:700;">
      <span style="color:#F5B82E;display:block;font-weight:900;margin-bottom:4px;">Follow Gate Active</span>
      Bina follow ke DM nahi jaayega
    </div>
  </div>
</div>

<div class="sub-pill" id="sub"></div>
<div class="footer" id="footer">
  <div class="rail-track" id="railTrack"></div>
  <div class="rail-fill" id="railFill"></div>
  <div class="stage-lbl" id="lbl0" style="left:220px;">HOOK</div>
  <div class="stage-dot" id="dot0" style="left:220px;"></div>
  <div class="stage-lbl" id="lbl1" style="left:540px;">SYSTEM</div>
  <div class="stage-dot" id="dot1" style="left:540px;"></div>
  <div class="stage-lbl" id="lbl2" style="left:860px;">CLONE</div>
  <div class="stage-dot" id="dot2" style="left:860px;"></div>
  <div class="handle" id="hdl">@shyam.decode</div>
</div>

<script>
const CHUNKS = {json.dumps(CHUNKS)};
const CAPTIONS = {{
  "01_hook": '60 sec mein viral <span class="hi">DECODE!</span>',
  "02_input": '1 trending <span class="hi">Reel link</span> dala...',
  "03_output": '<span class="hi">10 sec</span> mein Google Sheet <span class="hi">READY!</span>',
  "04_paid": 'Paid tools: <span class="hi">Rs 4,000/mo!</span>',
  "05_free": 'n8n + Gemini: <span class="hi">Rs 0 FREE!</span>',
  "06_nodes": 'Bas 3 <span class="hi">nodes</span> connect karo!',
  "07_import": '1 JSON import, <span class="hi">AUTO-RUN!</span>',
  "08_rule": 'Ek honest <span class="hi">rule</span> yaad rakho:',
  "09_original": 'Structure seekho, <span class="hi">COPY MAT KARO!</span>',
  "10_cta": '<span class="hi">n8n JSON</span> + Gemini prompt chahiye?',
  "11_follow": 'Follow karke comment karo <span class="hi">CLONE!</span>',
  "12_loop": 'Poora kit DM — viral hooks <span class="hi">chahiye toh...</span>'
}};

const ease = t => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
const spring = t => {{
  t = Math.max(0, Math.min(1, t));
  return 1 - Math.pow(2, -10 * t) * Math.cos((t * 10 - 0.75) * (2 * Math.PI / 3));
}};

function activeChunk(t) {{
  for (const c of CHUNKS) if (t >= c.start && t < c.end) return c;
  return CHUNKS[CHUNKS.length - 1];
}}

window.seek = (t) => {{
  const ch = activeChunk(t);
  const beat = ch.beat;
  const bt = t - ch.start;

  for (let i = 0; i < 6; i++) {{
    document.getElementById('s' + i).className = 'scene s' + i + '-bg' + (i === beat ? ' active' : '');
  }}

  if (beat === 0) {{
    const s = spring(bt / 0.48);
    document.getElementById('s0wrap').style.transform = `scale(${{0.82 + 0.18 * s}})`;
  }} else if (beat === 1) {{
    const b1Start = CHUNKS[1].start;
    const lt = t - b1Start;
    const intro = ease(lt / 0.9);
    const zoom = lt < 1.6 ? 1.0 : 1.0 + 0.12 * ease((lt - 1.6) / 1.8);
    const rx = 12 * (1 - intro) - 4 * ease((lt - 1.8) / 1.5);
    const ry = -14 * (1 - intro) + Math.sin(lt * 1.1) * 2.5;
    document.getElementById('s1win').style.transform = `scale(${{zoom}}) rotateX(${{rx}}deg) rotateY(${{ry}}deg)`;
    document.getElementById('s1n1').className = 'node-card' + (lt >= 0.2 ? ' active' : '');
    document.getElementById('s1n2').className = 'node-card' + (lt >= 1.2 ? ' active' : '');
    document.getElementById('s1n3').className = 'node-card' + (lt >= 2.1 ? ' done' : '');
    const p1 = document.getElementById('s1pkt1');
    if (lt >= 0.3 && lt <= 1.3) {{ p1.setAttribute('cx', 248 + (lt - 0.3) * 56); p1.setAttribute('opacity', 1); }}
    else p1.setAttribute('opacity', 0);
    const p2 = document.getElementById('s1pkt2');
    if (lt >= 1.3 && lt <= 2.3) {{ p2.setAttribute('cx', 552 + (lt - 1.3) * 56); p2.setAttribute('opacity', 1); }}
    else p2.setAttribute('opacity', 0);
    [['s1r1', 2.0], ['s1r2', 2.9], ['s1r3', 3.8]].forEach(([id, st]) => {{
      const p = ease((lt - st) / 0.5);
      const el = document.getElementById(id);
      el.style.opacity = p;
      el.style.transform = `translateY(${{(1 - p) * 24}}px)`;
    }});
  }} else if (beat === 2) {{
    const lt = t - CHUNKS[3].start;
    const cam = ease(lt / 3.2);
    const cx = 560 + cam * 70;
    const cy = 780 - cam * 140;
    const sc = 0.92 + 0.14 * cam;
    document.getElementById('s2world').style.transform = `translate(${{540 - cx * sc}}px, ${{860 - cy * sc}}px) scale(${{sc}})`;
    const d2 = ease((lt - 1.4) / 2.2);
    document.getElementById('s2p2').style.strokeDashoffset = 900 * (1 - d2);
  }} else if (beat === 3) {{
    const lt = t - CHUNKS[5].start;
    let cx = 550, cy = 520, sc = 1.05;
    if (lt < 2.5) {{
      const u = ease(lt / 2.2);
      cx = 550 + 500 * u; cy = 520 + 380 * u; sc = 1.05;
    }} else {{
      const u = ease((lt - 2.5) / 2.5);
      cx = 1050 + 500 * u; cy = 900 + 380 * u; sc = 1.05 + 0.06 * u;
    }}
    document.getElementById('s3world').style.transform = `translate(${{540 - cx * sc}}px, ${{880 - cy * sc}}px) scale(${{sc}})`;
    document.getElementById('s3p1').style.strokeDashoffset = 1000 * (1 - ease(lt / 1.8));
    document.getElementById('s3p2').style.strokeDashoffset = 1000 * (1 - ease((lt - 2.2) / 1.8));
  }} else if (beat === 4) {{
    const lt = t - CHUNKS[7].start;
    const p1 = ease(lt / 0.5);
    const p2 = ease((lt - 1.4) / 0.5);
    document.getElementById('s4c1').style.opacity = p1;
    document.getElementById('s4c1').style.transform = `translateY(${{(1 - p1) * 30}}px)`;
    document.getElementById('s4c2').style.opacity = p2;
    document.getElementById('s4c2').style.transform = `translateY(${{(1 - p2) * 30}}px)`;
  }} else if (beat === 5) {{
    const lt = t - CHUNKS[9].start;
    const nChars = Math.max(1, Math.min(5, Math.floor((lt / 2.0) * 5) + 1));
    document.getElementById('s5typed').textContent = "CLONE".slice(0, nChars) + "|";
    const posted = ch.id === "12_loop";
    const btn = document.getElementById('s5btn');
    btn.textContent = posted ? "POSTED" : "POST";
    btn.style.background = posted ? "#F5B82E" : "#AE0805";
    btn.style.color = posted ? "#240806" : "#FFF";
  }}

  // Subtitles & Footer
  document.getElementById('sub').innerHTML = CAPTIONS[ch.id] || '';
  const darkBg = beat !== 3;
  const activeIdx = beat <= 1 ? 0 : (beat <= 4 ? 1 : 2);
  const accent = darkBg ? '#F5B82E' : '#AE0805';
  const muted = darkBg ? 'rgba(255,255,255,0.28)' : 'rgba(36,8,6,0.25)';
  document.getElementById('railTrack').style.background = muted;
  document.getElementById('railFill').style.background = accent;
  document.getElementById('railFill').style.width = (activeIdx * 320) + 'px';
  for (let i = 0; i < 3; i++) {{
    const c = i <= activeIdx ? accent : muted;
    document.getElementById('lbl' + i).style.color = c;
    document.getElementById('dot' + i).style.background = c;
  }}
  document.getElementById('hdl').style.color = darkBg ? '#E2E8F0' : '#4A2620';
}};
</script>
</body>
</html>
"""


def main():
    cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
        "-i", str(AUDIO_WAV),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        str(OUT_MP4),
    ]
    print(f"Rendering {TOTAL_FRAMES} Hybrid C->A->B frames ({DURATION:.2f}s @ {FPS}fps)...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page.set_content(HTML_DOC)
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        for fi in range(TOTAL_FRAMES):
            page.evaluate(f"window.seek({fi / FPS:.4f})")
            proc.stdin.write(page.screenshot(type="png"))
        proc.stdin.close()
        ret = proc.wait()
        browser.close()
        if ret != 0:
            raise RuntimeError(f"FFmpeg exited with code {ret}")

    # Extract 9 QA stills + 3x3 contact sheet
    ts_list = np.linspace(0.5, max(1.0, DURATION - 1.0), 9)
    tiles = []
    for i, ts in enumerate(ts_list):
        out_still = QA_DIR / f"qa_{i:02d}.png"
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(OUT_MP4),
            "-frames:v", "1", str(out_still), "-loglevel", "error"
        ], check=True)
        tiles.append(Image.open(out_still).resize((540, 960), Image.Resampling.LANCZOS))

    pad = 18
    sheet = Image.new("RGB", (540 * 3 + pad * 4, 960 * 3 + pad * 4), (20, 16, 14))
    for i, tile in enumerate(tiles):
        r, c = divmod(i, 3)
        sheet.paste(tile, (pad + c * (540 + pad), pad + r * (960 + pad)))
    sheet.save(QA_SHEET)
    print(f"DONE! Saved: {OUT_MP4}")
    print(f"QA Sheet: {QA_SHEET}")


if __name__ == "__main__":
    main()
