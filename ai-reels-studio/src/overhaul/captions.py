import argparse
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TIMING = ROOT / "audio" / "word_timing.json"
SUBS = ROOT / "subs"
REVIEW = ROOT / "review"


def srt_time(seconds):
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    whole, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{whole:02},{millis:03}"


def load_cues(path):
    cues = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(cues, list) or not cues:
        raise ValueError(f"Expected a non-empty caption list in {path}")
    ordered = []
    for cue in cues:
        start, end, text = cue["start"], cue["end"], cue["text"]
        if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end
                and isinstance(text, str) and text.strip()
                and (not ordered or start > ordered[-1]["start"])):
            raise ValueError(f"Invalid or unordered caption cue in {path}: {cue}")
        if ordered:
            ordered[-1]["end"] = min(ordered[-1]["end"], start)
        ordered.append(dict(cue))
    return ordered


def write_srt(cues, destination):
    lines = []
    for i, cue in enumerate(cues, 1):
        lines += [str(i), f"{srt_time(cue['start'])} --> {srt_time(cue['end'])}",
                  cue["text"], ""]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Generate caption cues or export them as SRT.")
    parser.add_argument("--from-cues", type=Path)
    parser.add_argument("--output", type=Path, default=SUBS / "episode_001.srt")
    args = parser.parse_args()
    if args.from_cues:
        write_srt(load_cues(args.from_cues), args.output)
        return
    source = json.loads(TIMING.read_text(encoding="utf-8"))
    words = source["words"]
    groups = []
    for shot in source["shots"]:
        shot_words = [word for word in words
                      if shot["starts_at"] - 0.02 <= word["start"] <= shot["ends_at"] + 0.02]
        if not shot_words:
            continue
        group_count = max(1, (len(shot_words) + 4) // 5)
        base, remainder = divmod(len(shot_words), group_count)
        offset = 0
        for i in range(group_count):
            size = base + (1 if i < remainder else 0)
            groups.append(shot_words[offset:offset + size])
            offset += size

    cues = []
    for group in groups:
        start = group[0]["start"]
        end = group[-1]["end"]
        if end - start < 0.25:
            end = min(start + 0.35, 48.0)
        text = " ".join(w["text"] for w in group)
        text = re.sub(r"\s+([,.;:!?])", r"\1", text)
        text = text.replace("Shyam. Decoded", "Shyam.Decoded")
        cues.append({
            "start": round(start, 3), "end": round(end, 3),
            "text": text,
            "words": len(group),
        })
    REVIEW.mkdir(parents=True, exist_ok=True)
    (REVIEW / "captions.json").write_text(json.dumps(cues, indent=2, ensure_ascii=False),
                                            encoding="utf-8")
    write_srt(cues, args.output)
    print(f"Generated {len(cues)} word-timed caption cues")


if __name__ == "__main__":
    main()
