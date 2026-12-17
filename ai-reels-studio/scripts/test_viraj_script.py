import json
import subprocess
import urllib.error
import urllib.request
import wave
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.provider_boundary import open_provider
import numpy as np

STUDIO = Path(__file__).resolve().parents[1]
ENV_PATH = STUDIO / ".env"
CONFIG_PATH = STUDIO / "config" / "voice.json"
OUT_DIR = STUDIO / "deliverables" / "full-reel-master"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Load env
key = ""
for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
    if line.startswith("ELEVENLABS_API_KEY="):
        key = line.split("=", 1)[1].strip()

voice_config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
VOICE_ID = voice_config.get("voice_id", "3AMU7jXQuQa3oRvRqUmb")
MODEL_ID = voice_config.get("model_id", "eleven_multilingual_v2")
SETTINGS = voice_config.get("voice_settings", {
    "speed": 1.08,
    "stability": 0.42,
    "similarity_boost": 0.8,
    "style": 0.05,
    "use_speaker_boost": True,
})

print(f"Using Voice: {voice_config.get('voice_name')} (ID: {VOICE_ID})")
print(f"Model: {MODEL_ID}")
print(f"Settings: {SETTINGS}")

# 6 Narrative Beats customized for Shyam.Decoded
BEATS = [
    {
        "id": "beat_01_hook",
        "text": "आपकी last reel flop क्यों हुई, ये आप इस simple Claude Code plugin से तुरंत पता कर सकते हो, और ये totally free है।",
        "target_start": 0.0,
        "target_end": 5.33,
    },
    {
        "id": "beat_02_proof",
        "text": "मैंने अपने पिछले 10 posts पर यही method use किया और मुझे मिले 1.3 million से ज़्यादा views, जबकि मेरे सिर्फ 9,000 followers हैं।",
        "target_start": 5.33,
        "target_end": 12.00,
    },
    {
        "id": "beat_03_tool",
        "text": "इसका नाम है Content Skills. बस Insights से अपने numbers paste करो, और ये उन सवालों के answers देता है जो सच में matter करते हैं।",
        "target_start": 12.00,
        "target_end": 16.66,
    },
    {
        "id": "beat_04_diagnostic",
        "text": "लोग first 3 seconds में क्यों scroll away कर गए? बीच में retention drop क्यों हुआ? और क्या आपका account unoriginal content के लिए suppress हो रहा है?",
        "target_start": 16.66,
        "target_end": 22.66,
    },
    {
        "id": "beat_05_audit",
        "text": "फिर ये आपको बताता है कि exactly क्या fix करना है, और दोबारा post करने से पहले trial reel से नए version को test कैसे करना है।",
        "target_start": 22.66,
        "target_end": 28.00,
    },
    {
        "id": "beat_06_cta",
        "text": "Comment में लिखो 'GROW' और मैं ये plugin direct आपके DMs में भेज दूंगा। Shyam Decoded.",
        "target_start": 28.00,
        "target_end": 32.66,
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

# Synthesize all 6 beats
for i, beat in enumerate(BEATS, 1):
    mp3_file = OUT_DIR / f"{beat['id']}_viraj.mp3"
    print(f"Synthesizing Beat {i}: {beat['id']}...")
    synthesize_text(beat["text"], mp3_file)
    dur = get_duration(mp3_file)
    slot = beat["target_end"] - beat["target_start"]
    print(f"  -> Generated: {mp3_file.name} ({dur:.2f}s, target slot: {slot:.2f}s)")
