import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError

from src import generate_voice_elevenlabs as legacy
from src import provider_boundary as boundary
from src.overhaul import narration


class ProviderBoundaryTests(unittest.TestCase):
    def test_missing_and_stale_approval_deny_both_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            for approval in ("", "0" * 64):
                with patch.dict(os.environ, {"SHYAM_APPROVED_SYNTHESIS_SHA256": approval, "ELEVENLABS_API_KEY": "fixture"}), patch.object(boundary, "urlopen") as provider:
                    with self.assertRaises(PermissionError):
                        legacy.synthesize("fixture", Path(directory) / "new.mp3", "fixture")
                    with self.assertRaises(PermissionError):
                        narration._request("text-to-speech/fixture", {"text": "changed"})
                    provider.assert_not_called()

    def test_forged_exact_hash_and_retries_never_reach_provider(self):
        body = {"text": "fixture"}
        url = "https://api.elevenlabs.io/v1/text-to-speech/fixture"
        digest = hashlib.sha256(url.encode() + b"\0" + b'{"text": "fixture"}').hexdigest()
        with patch.dict(os.environ, {"SHYAM_APPROVED_SYNTHESIS_SHA256": digest,
                                     "ELEVENLABS_API_KEY": "fixture"}), patch.object(boundary, "urlopen") as provider:
            for _ in range(2):
                with self.assertRaises(PermissionError):
                    narration._request("text-to-speech/fixture", body)
            provider.assert_not_called()

    def test_legacy_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "voice.mp3"
            target.write_bytes(b"original")
            with patch.object(boundary, "urlopen") as provider:
                with self.assertRaises(FileExistsError):
                    legacy.synthesize("fixture", target, "fixture")
                provider.assert_not_called()
            self.assertEqual(target.read_bytes(), b"original")

    def test_missing_credentials_and_redacted_error(self):
        with patch.dict(os.environ, {"ELEVENLABS_API_KEY": ""}), patch.object(boundary, "urlopen") as provider:
            with self.assertRaises(RuntimeError):
                narration._request("models")
            provider.assert_not_called()
            with patch.dict(os.environ, {"ELEVENLABS_API_KEY": "fixture-secret"}):
                provider.side_effect = URLError("fixture-secret")
                with self.assertRaisesRegex(RuntimeError, "^ElevenLabs connection failed\\.$"):
                    narration._request("models")
