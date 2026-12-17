"""Stage owner-supplied narration for an editorial episode without granting approval."""
import argparse
import hashlib
import json
import math
import shutil
import wave
from pathlib import Path
from tempfile import TemporaryDirectory


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def import_audio(folder, wav, original, timing):
    folder = folder.resolve()
    manifest = json.loads((folder / "episode.json").read_text(encoding="utf-8-sig"))
    if manifest.get("mode") == "silent-proof" or manifest.get("approvals", {}).get("script") != "approved":
        raise ValueError("A narrated episode with an approved script is required.")
    script = (folder / manifest["script"]).resolve()
    if not script.is_relative_to(folder):
        raise ValueError("Episode script must stay within its folder.")
    text = script.read_text(encoding="utf-8-sig").strip()
    evidence = json.loads(timing.read_text(encoding="utf-8-sig"))
    request = evidence["request"]
    approved = json.loads((Path(__file__).resolve().parents[1] / "config/voice.json").read_text(encoding="utf-8-sig"))
    if not text or request.get("text") != text or any(request.get(key) != approved[key] for key in ("voice_id", "model_id", "voice_settings")):
        raise ValueError("Timing request must match the approved script and voice configuration.")
    with wave.open(str(wav), "rb") as stream:
        if not stream.getnframes() or stream.getnchannels() not in (1, 2):
            raise ValueError("Supply nonempty mono or stereo PCM WAV.")
        duration = stream.getnframes() / stream.getframerate()
    alignment = evidence["alignment"]
    chars, starts, ends = (alignment[key] for key in ("characters", "character_start_times_seconds", "character_end_times_seconds"))
    if "".join(chars) != text or len(chars) != len(starts) or len(chars) != len(ends) or any(
        not (math.isfinite(a) and math.isfinite(b) and 0 <= a <= b <= duration)
        for a,b in zip(starts, ends)
    ) or starts != sorted(starts) or ends != sorted(ends):
        raise ValueError("Timing must cover the exact script with ordered timestamps inside the WAV.")
    if original.suffix.lower() not in {".wav", ".mp3", ".m4a"} or not original.stat().st_size:
        raise ValueError("Supply the original provider media.")
    source_files = {"listening.wav": wav, "original"+original.suffix.lower(): original, "timing.json": timing}
    hashes = {name: sha(path) for name,path in source_files.items()}
    script_hash = sha(script)
    parent = folder / "narration"
    if parent.is_symlink() or parent.is_junction():
        raise ValueError("Narration directory must be local to the episode.")
    parent.mkdir(exist_ok=True)
    identity = hashlib.sha256(json.dumps([script_hash, hashes], sort_keys=True).encode()).hexdigest()
    target = parent / ("manual-" + identity)
    with TemporaryDirectory(dir=parent) as temporary:
        stage = Path(temporary) / "package"
        stage.mkdir()
        for name, path in source_files.items():
            shutil.copyfile(path, stage / name)
            if sha(stage / name) != hashes[name]:
                raise ValueError("An input changed during import.")
        (stage / "import.json").write_text(json.dumps({
            "episode": manifest.get("id"), "script_sha256": script_hash, "files": hashes,
            "source": "owner-supplied; provider and voice provenance require human review",
            "approval": "pending"
        }, indent=2)+"\n", encoding="utf-8")
        if target.exists():
            raise FileExistsError(target)
        stage.rename(target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("episode", "wav", "original", "timing"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    print(import_audio(args.episode, args.wav, args.original, args.timing))


if __name__ == "__main__":
    main()
