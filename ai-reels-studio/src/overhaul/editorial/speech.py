"""Approved Viraj synthesis and content-addressed preservation."""
import hashlib
import json
from ...provider_boundary import deny_synthesis

from ..engine import ROOT


def generate(folder):
    manifest=json.loads((folder/"episode.json").read_text(encoding="utf-8-sig"))
    if manifest.get("approvals",{}).get("script")!="approved":
        raise ValueError("Approve the script first")
    if manifest.get("mode")=="silent-proof":
        raise ValueError("This manifest is a silent proof")
    script=(folder/manifest["script"]).resolve()
    if not script.is_relative_to(folder.resolve()):
        raise ValueError("Script must stay inside its episode folder")
    text=script.read_text(encoding="utf-8-sig").strip()
    cfg=json.loads((ROOT/"config/voice.json").read_text(encoding="utf-8-sig"))
    if (cfg["voice_id"]!="3AMU7jXQuQa3oRvRqUmb" or cfg["human_voice_approval"]!="approved"
            or cfg["voice_settings"]["speed"]!=1.08 or not text):
        raise ValueError("Approved Viraj settings and a nonempty script are required")
    payload={"text":text,"model_id":cfg["model_id"],"voice_settings":cfg["voice_settings"]}
    signature={"voice_id":cfg["voice_id"],**payload}
    digest=hashlib.sha256(json.dumps(signature,sort_keys=True).encode()).hexdigest()
    cache=ROOT/"episodes"/".narration-cache"
    target=cache/digest
    required=("original.mp3","timing.json","listening.wav")
    if target.is_dir() and all((target/name).is_file() for name in required):
        return target
    deny_synthesis()
