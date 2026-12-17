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
OUT_DIR = STUDIO / "deliverables" / "full-reel-master" / "pronunciation_test"
OUT_DIR.mkdir(parents=True, exist_ok=True)

key = ""
for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
    if line.startswith("ELEVENLABS_API_KEY="):
        key = line.split("=", 1)[1].strip()

voice_config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
VOICE_ID = voice_config.get("voice_id", "3AMU7jXQuQa3oRvRqUmb")
MODEL_ID = voice_config.get("model_id", "eleven_multilingual_v2")

SETTINGS = {
    "speed": 1.15,
    "stability": 0.45,
    "similarity_boost": 0.85,
    "style": 0.05,
    "use_speaker_boost": True,
}

TESTS = [
    # Beat 1 variations
    ("beat1_v1", "आपकी लास्ट रील क्यों फ़्लॉप हुई? ये फ़्री Claude Code प्लगइन तुरंत बताएगा।"),
    ("beat1_v2", "आपकी लास्ट रील क्यों फ़्लॉप हुई? ये फ़्री क्लॉड कोड प्लगइन तुरंत बताएगा।"),
    ("beat1_v3", "आपकी लास्ट रील क्यों फ़्लॉप हुई? ये फ़्री क्लाउड कोड प्लगइन तुरंत बताएगा।"),
    # Beat 3 variations
    ("beat3_v1", "प्लगइन है Content Skills. Insights के नंबर्स पेस्ट करो, और ये रियल इशूज़ पकड़ लेगा।"),
    ("beat3_v2", "प्लगइन है कंटेंट स्किल्स। इंसाइट्स के नंबर्स पेस्ट करो, और ये रियल इशूज़ पकड़ लेगा।"),
    # Beat 6 variations
    ("beat6_v1", "कमेंट करो GROW, सेटअप लिंक डायरेक्ट DM में। Shyam Decoded."),
    ("beat6_v2", "कमेंट करो ग्रो, सेटअप लिंक डायरेक्ट डीएम में। श्याम डीकोडेड।"),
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

for name, text in TESTS:
    p = OUT_DIR / f"{name}.mp3"
    synthesize_text(text, p)
    print(f"Generated {name}.mp3")
