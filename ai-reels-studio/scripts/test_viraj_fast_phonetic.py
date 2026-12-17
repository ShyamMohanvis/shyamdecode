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

# Fast, energetic viral speed: 1.18x
# Stability 0.40, similarity 0.82 for dynamic expression
SETTINGS_FAST = {
    "speed": 1.18,
    "stability": 0.40,
    "similarity_boost": 0.82,
    "style": 0.08,
    "use_speaker_boost": True,
}

# Phonetically perfected Devanagari tech script
PHONETIC_BEATS = [
    {
        "id": "beat1_fast",
        "text": "आपकी लास्ट रील क्यों फ़्लॉप हुई? ये फ़्री क्लॉड कोड प्लगइन तुरंत बताएगा।",
    },
    {
        "id": "beat2_fast",
        "text": "लास्ट दस पोस्ट्स पर यही यूज़ करके 1.3 मिलियन व्यूज़ मिले—सिर्फ़ नौ हज़ार फ़ॉलोअर्स पर।",
    },
    {
        "id": "beat3_fast",
        "text": "प्लगइन है कंटेंट स्किल्स। इंसाइट्स के नंबर्स पेस्ट करो, और ये रियल इशूज़ पकड़ लेगा।",
    },
    {
        "id": "beat4_fast",
        "text": "फ़र्स्ट तीन सेकेंड्स में ड्रॉप क्यों? बीच में ड्रॉप-ऑफ़ क्यों? क्या अनओरिजिनल कंटेंट की पेनल्टी लगी?",
    },
    {
        "id": "beat5_fast",
        "text": "ये एक्ज़ैक्ट फ़िक्सेस देगा, और रीपोस्ट से पहले ट्रायल रील रन करके नया वर्जन टेस्ट कराएगा।",
    },
    {
        "id": "beat6_fast",
        "text": "कमेंट करो GROW, सेटअप लिंक डायरेक्ट डीएम में। श्याम डीकोडेड।",
    },
]

def synthesize_text(text: str, output_path: Path):
    payload = {
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": SETTINGS_FAST,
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
for b in PHONETIC_BEATS:
    target_mp3 = OUT_DIR / f"{b['id']}.mp3"
    synthesize_text(b["text"], target_mp3)
    d = get_duration(target_mp3)
    total_dur += d
    print(f"{b['id']}: {d:.2f}s -> {target_mp3.name}")

print(f"\nTotal Pure Speech Duration at 1.18x: {total_dur:.2f}s")
