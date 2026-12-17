"""Frame-indexed episode state. Configuration timestamps are absolute frame indices."""
from bisect import bisect_right
from dataclasses import dataclass
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EPISODE = json.loads((ROOT / "config/episode.json").read_text(encoding="utf-8"))
EVENTS = json.loads((ROOT / "config/token_timeline.json").read_text(encoding="utf-8"))
FPS = EPISODE["fps"]
SHOTS = EPISODE["shots"]
STARTS = tuple(round(s["start"] * FPS) for s in SHOTS)


@dataclass(frozen=True)
class FrameState:
    frame: int
    shot_index: int
    local_time: float
    first_token_id: str | None
    tokens: tuple[str, ...]
    active_cycle: tuple | None

    @property
    def time(self):
        return self.frame / FPS


def compile_frame(frame):
    if not 0 <= frame < EPISODE["frames"]:
        raise ValueError(f"Episode frame out of range: {frame}")
    index = bisect_right(STARTS, frame) - 1
    event = EVENTS
    token = event["token"]
    answer = (token["text"],) if frame >= event["dock"] else ()
    answer += tuple(word for _, dock, word in event["cycles"] if frame >= dock)
    active = next((tuple(cycle) for cycle in event["cycles"] if cycle[0] <= frame < cycle[1]), None)
    return FrameState(frame, index, (frame - STARTS[index]) / FPS,
                      token["id"] if frame >= event["start"] else None, answer, active)

