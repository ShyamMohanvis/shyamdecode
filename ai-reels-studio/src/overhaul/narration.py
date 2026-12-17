"""Opt-in phrase synthesis. Rendering never makes network calls."""
import hashlib
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request
from ..provider_boundary import deny_synthesis, open_provider

from .timeline import ROOT


def _request(path, payload=None):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("ELEVENLABS_API_KEY is required for an explicit synthesis request.")
    request = Request("https://api.elevenlabs.io/v1/" + path,
                      data=json.dumps(payload).encode() if payload else None,
                      headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with open_provider(request, timeout=90) as response:
            return json.load(response), response.headers.get("request-id")
    except HTTPError as error:
        raise RuntimeError(f"ElevenLabs returned HTTP {error.code}. No automatic retry.") from None


def synthesize_phrase(text, cache_dir: Path):
    if not text.strip():
        raise ValueError("A nonempty approved phrase is required.")
    voice = json.loads((ROOT / "config/voice.json").read_text(encoding="utf-8"))
    settings = voice["voice_settings"]
    payload = {"text": text, "model_id": voice["model_id"], "voice_settings": settings}
    identity = json.dumps({"voice_id": voice["voice_id"], **payload}, sort_keys=True)
    digest = hashlib.sha256(identity.encode()).hexdigest()
    cache = cache_dir / f"{digest}.json"
    if cache.is_file():
        return cache
    deny_synthesis()
