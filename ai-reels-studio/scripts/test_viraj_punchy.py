import json
import subprocess
import urllib.request
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.provider_boundary import open_provider

STUDIO = Path(__file__).resolve().parents[1]
ENV_PATH = STUDIO / ".env"
CONFIG_PATH = STUDIO / "config" / "voice.json"
OUT_DIR = STUDIO / "deliverables" / "full-reel-master"

key = ""
for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
    if line.startswith("ELEVENLABS_API_KEY="):
        key = line.split("=", 1)[1].strip()

voice_config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
VOICE_ID = voice_config.get("voice_id", "3AMU7jXQuQa3oRvRqUmb")
MODEL_ID = voice_config.get("model_id", "eleven_multilingual_v2")
SETTINGS = {
    "speed": 1.10,
    "stability": 0.45,
    "similarity_boost": 0.85,
    "style": 0.05,
    "use_speaker_boost": True,
}

PUNCHY_BEATS = [
    {
        "id": "beat1_hook",
        "text": "आपकी last reel क्यों flop हुई? ये free Claude Code plugin तुरंत बताएगा।",
    },
    {
        "id": "beat2_proof",
        "text": "Last 10 posts पर यही use करके 1.3 million views मिले—सिर्फ 9,000 followers पर।",
    },
    {
        "id": "beat3_tool",
        "text": "Plugin है Content Skills. Insights के numbers paste करो, और ये real issues पकड़ लेगा।",
    },
    {
        "id": "beat4_diagnostic",
        "text": "First 3 seconds में drop क्यों? बीच में drop-off क्यों? क्या unoriginal content की penalty लगी?",
    },
    {
        "id": "beat5_audit",
        "text": "ये exact fixes देगा, और repost से पहले trial reel run करके नया version test कराएगा।",
    },
    {
        "id": "beat6_cta",
        "text": "Comment करो GROW, setup link direct DM में। Shyam Decoded.",
    },
]

def synthesize_text(text: str, output_path: Path):
    payload = {
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": SETTINGS,
    }
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST"
    )
    with open_provider(req, timeout=60) as resp:
        output_path.write_bytes(resp.read())

def get_duration(p: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p)
    ]
    res = subprocess.check_output(cmd, text=True)
    return float(res.strip())

total_dur = 0.0
for b in PUNCHY_BEATS:
    target_mp3 = OUT_DIR / f"{b['id']}_punchy.mp3"
    synthesize_text(b["text"], target_mp3)
    d = get_duration(target_mp3)
    total_dur += d
    print(f"{b['id']}: {d:.2f}s -> {target_mp3.name}")

print(f"\nTotal Spoken Duration: {total_dur:.2f}s")
