import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request

from src import provider_boundary
from tools.import_narration import import_audio


class NarrationImportTests(unittest.TestCase):
    def test_stages_exact_package_and_leaves_approval_for_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = folder / "episode.json"
            manifest.write_text('{"script":"script.txt","approvals":{"script":"approved"}}')
            (folder / "script.txt").write_text("OK")
            wav = folder / "voice.wav"
            with wave.open(str(wav), "wb") as stream:
                stream.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                stream.writeframes(bytes(16000))
            config = json.loads(Path("config/voice.json").read_text(encoding="utf-8-sig"))
            request = {key: config[key] for key in ("voice_id", "model_id", "voice_settings")}
            timing = folder / "timing.json"
            timing.write_text(json.dumps({"request": {**request, "text": "OK"}, "alignment": {
                "characters": ["O", "K"], "character_start_times_seconds": [0, .1],
                "character_end_times_seconds": [.1, .2]}}))
            before = manifest.read_bytes()
            target = import_audio(folder, wav, wav, timing)
            self.assertEqual((target / "listening.wav").read_bytes(), wav.read_bytes())
            self.assertEqual((target / "original.wav").read_bytes(), wav.read_bytes())
            self.assertEqual(manifest.read_bytes(), before)
            with self.assertRaises(FileExistsError):
                import_audio(folder, wav, wav, timing)
            (folder / "script.txt").write_text("Changed")
            with self.assertRaises(ValueError):
                import_audio(folder, wav, wav, timing)

    def test_provider_rejects_unknown_gets_and_redirects(self):
        with patch.object(provider_boundary, "urlopen") as transport:
            for url in ("https://example.org/v1/models", "https://api.elevenlabs.io/v1/history",
                        "https://api.elevenlabs.io/v1/voices?extra=true"):
                with self.assertRaises(PermissionError):
                    provider_boundary.open_provider(Request(url), timeout=1)
            transport.assert_not_called()
        self.assertIsNone(provider_boundary.NoRedirect().redirect_request(
            Request("https://api.elevenlabs.io/v1/models"), None, 302, "", {}, "https://example.org/"))
