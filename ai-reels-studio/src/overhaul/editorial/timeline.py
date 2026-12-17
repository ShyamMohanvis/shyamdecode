"""Manifest validation and immutable, frame-indexed object state."""
import json
import re
import wave
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path

from .theme import BRAND, FPS, PALETTE, progress

BEAT_FIELDS = ("spoken", "purpose", "visual", "support", "headline", "action",
               "transition", "audio_cue", "understanding")
COMPONENTS = {"headline", "question", "document", "comparison", "cause_effect",
              "process", "before_after", "evidence", "diagram", "counter", "illustration"}
APPROVALS = ("script", "voice", "storyboard", "proof", "animatic")
BRANDING = re.compile(r"@shyam\.?decoded?|shyam[.\s_-]+decoded?|@shyam\.decode", re.I)


@dataclass(frozen=True)
class Pose:
    xy: tuple
    visible: bool
    scale: float
    value: str


class Episode:
    def __init__(self, manifest):
        self.path = Path(manifest).resolve()
        self.data = json.loads(self.path.read_text(encoding="utf-8-sig"))
        d = self.data
        if d["schema"] != 1 or d["brand"] != BRAND["version"] or d["fps"] != FPS:
            raise ValueError("Unsupported manifest version, brand or frame rate")
        if not re.fullmatch(r"ep[0-9]+-[a-z0-9-]+", d["id"]):
            raise ValueError("Invalid episode ID")
        self.scenes = d["beats"]
        self.starts = [b["frame"] for b in self.scenes]
        if not self.starts or self.starts[0] != 0 or self.starts != sorted(set(self.starts)):
            raise ValueError("Beats must start at zero and have increasing frame indices")
        self.speech = self.asset(d["narration"]) if d.get("narration") else None
        self.proof_only = d.get("mode") == "silent-proof"
        script = self.asset(d["script"]).read_text(encoding="utf-8-sig")
        if not script.strip():
            raise ValueError("Missing episode script text")
        if self.speech:
            with wave.open(str(self.speech)) as wav:
                samples, rate = wav.getnframes(), wav.getframerate()
            self.education = (samples*FPS + rate-1)//rate
        elif self.proof_only:
            self.education = d["proof_frames"]
        else:
            raise ValueError("Narrated rendering requires a real narration WAV")
        self.outro_start = self.education + BRAND["outro"]["pre_roll_frames"]
        self.frames = self.outro_start + BRAND["outro"]["duration_frames"]
        self.captions = d.get("captions", [])
        for b in self.scenes:
            if not isinstance(b["frame"], int) or not 0 <= b["frame"] < self.education:
                raise ValueError("Beat lies outside education section")
            if any(not isinstance(b[k], str) or not b[k].strip() for k in BEAT_FIELDS):
                raise ValueError("Every beat needs its editorial brief")
            if b["component"] not in COMPONENTS or b["palette"] not in PALETTE:
                raise ValueError("Unknown component or palette role")
            self.clean(" ".join((b["headline"], b.get("annotation", ""), *b.get("labels", []))))
            if len(b["headline"].split("|")) > 2 or len(b.get("labels", [])) > 4:
                raise ValueError("Limit headlines to two lines and diagram labels to four")
            if b["component"] in {"document", "evidence", "comparison", "before_after"} and not 1 <= len(b.get("labels", [])) <= 2:
                raise ValueError("Evidence and document components need one or two labels")
        self.tracks = {}
        for obj in d.get("objects", []):
            if obj["id"] in self.tracks or obj["color"] not in PALETTE or obj["shape"] not in {"disc", "tile", "label"}:
                raise ValueError("Object ID must be unique and its color and shape valid")
            self.clean(obj.get("text",""))
            self.tracks[obj["id"]] = (obj, [(0, Pose(tuple(obj["xy"]), obj.get("visible", True),
                                                      obj.get("scale", 1), obj.get("text", "")), 0, "hold")])
        previous = -1
        for event in d.get("events", []):
            f = event["frame"]
            if f < previous or not 0 <= f < self.education or not event["meaning"].strip():
                raise ValueError("Events must be chronological and meaningful")
            previous = f
            _, keys = self.tracks[event["object"]]
            old_f, old, old_duration, _ = keys[-1]
            if f < old_f + old_duration or (len(keys) > 1 and f == old_f):
                raise ValueError("Overlapping events on a single object")
            target = event["to"]
            value = target.get("text", old.value)
            self.clean(value)
            preset = event.get("motion", "transform")
            duration = event.get("duration", BRAND["motion"][preset][0])
            if not isinstance(duration,int) or duration < 1 or f+duration > self.education:
                raise ValueError("Event duration lies outside education section")
            keys.append((f, Pose(tuple(target.get("xy",old.xy)), target.get("visible",old.visible),
                                 target.get("scale",old.scale), value), duration, preset))
        last = 0
        for cue in self.captions:
            if not last <= cue["start"] < cue["end"] <= self.education or not 1 <= len(cue["lines"]) <= 2:
                raise ValueError("Invalid, overlapping or outro caption")
            if all(len(line.split()) == 1 for line in cue["lines"]):
                raise ValueError("Caption needs a readable spoken phrase")
            self.clean(" ".join(cue["lines"]))
            last = cue["end"]
        self.caption_starts = [c["start"] for c in self.captions]
        self.treatment = None
        if d.get("grade_preset"):
            from .grading import Treatment
            self.treatment = Treatment(self.asset(d["grade_preset"]))
            if len(self.treatment.shots) != len(self.scenes):
                raise ValueError("Grading preset must supply one treatment per beat")

    def asset(self, value):
        target = (self.path.parent / value).resolve()
        if not target.is_relative_to(self.path.parent) or not target.is_file():
            raise ValueError(f"Missing or out-of-episode asset: {value}")
        return target

    def clean(self,text):
        if BRANDING.search(text):
            raise ValueError("Channel branding belongs only in the shared outro")
        if self.data.get("screen_language","en") == "en" and re.search(r"[\u0900-\u097f]", text):
            raise ValueError("English-only episode contains Devanagari screen text")

    def require(self, stage):
        needed = {"storyboard": 1, "proof": 3, "animatic": 4, "publication": 5}[stage]
        required = APPROVALS[:needed]
        if self.proof_only:
            if stage in {"animatic", "publication"}:
                raise ValueError("Silent proof cannot advance to full video")
            required = tuple(k for k in required if k != "voice")
        missing = [key for key in required if self.data.get("approvals",{}).get(key) != "approved"]
        if missing:
            raise ValueError("Approval required: " + ", ".join(missing))

    def beat(self, frame):
        return self.scenes[bisect_right(self.starts,frame)-1]

    def caption(self, frame):
        i = bisect_right(self.caption_starts,frame)-1
        return self.captions[i] if i >= 0 and frame < self.captions[i]["end"] else None

    def objects(self, frame):
        for obj, keys in self.tracks.values():
            i = bisect_right([k[0] for k in keys], frame)-1
            onset, new, duration, preset = keys[i]
            if i == 0 or frame >= onset+duration:
                yield obj, new
            else:
                old = keys[i-1][1]
                p = progress(frame-onset,preset,duration)
                yield obj, Pose(tuple(a+(b-a)*p for a,b in zip(old.xy,new.xy)),
                                new.visible if new.visible else old.visible,
                                old.scale+(new.scale-old.scale)*p, new.value)
