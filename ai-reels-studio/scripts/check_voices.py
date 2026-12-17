import json
import urllib.request
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.provider_boundary import open_provider

env_path = Path(__file__).resolve().parents[1] / ".env"
key = ""
for line in env_path.read_text(encoding="utf-8").splitlines():
    if line.startswith("ELEVENLABS_API_KEY="):
        key = line.split("=", 1)[1].strip()

req = urllib.request.Request("https://api.elevenlabs.io/v1/voices", headers={"xi-api-key": key})
with open_provider(req, timeout=30) as resp:
    voices = json.loads(resp.read().decode("utf-8"))["voices"]
    for v in voices:
        print(f"{v['voice_id']}: {v['name']} ({v.get('category')}) - {v.get('labels', {})}")
