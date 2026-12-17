import json
from pathlib import Path

from .captions import load_cues
from .safe_layout import BoundingBox, BRAND_BOX, CAPTION_BOX, MIN_GAP, validate_layout


ROOT = Path(__file__).resolve().parents[2]
EP = json.loads((ROOT / "config" / "episode.json").read_text(encoding="utf-8"))
CUES = load_cues(ROOT / "review" / "captions_final.json")


SHOT_LABELS = {
    "s01": [("opening_question", BoundingBox(140, 365, 940, 555))],
    "s02": [( "question_becomes_data", BoundingBox(170, 465, 910, 535) )],
    "s03": [( "text_to_tokens_title", BoundingBox(220, 130, 860, 210) ),
            ( "text_to_tokens_subtitle", BoundingBox(250, 465, 830, 535) )],
    "s04": [( "prompt_context", BoundingBox(250, 130, 830, 210) )],
    "s05": [( "what_comes_next", BoundingBox(250, 465, 830, 535) )],
    "s06": [("next_token_header", BoundingBox(140, 130, 940, 210)),
            ("illustrative_scores", BoundingBox(250, 375, 830, 425))],
    "s07": [("token_reply_header", BoundingBox(120, 130, 960, 210))],
    "s08": [("repeat_header", BoundingBox(220, 130, 860, 210)),
            ("repeat_subtitle", BoundingBox(160, 380, 920, 430)),
            ("repeat_choices", BoundingBox(45, 450, 1035, 1085))],
    "s09": [("answer_page", BoundingBox(48, 360, 1032, 1460))],
    "s10": [( "confidence_label", BoundingBox(170, 130, 910, 210) )],
    "s11": [( "verify_label", BoundingBox(170, 130, 910, 210) )],
}


def objects_for_time(time):
    if time >= 45.5:
        return [("brand_outro", BoundingBox(130, 810, 950, 1280)),
                ("end_handle", BoundingBox(300, 1220, 780, 1310)),
                ("caption_reserved", CAPTION_BOX)]
    objects = []
    for shot in EP["shots"]:
        if shot["start"] <= time < shot["end"]:
            objects.extend(SHOT_LABELS.get(shot["id"], []))
            break
    for cue in CUES:
        if cue["start"] <= time < cue["end"]:
            objects.append(("caption", CAPTION_BOX))
            break
    return objects


def main():
    collisions = []
    fps = EP["fps"]
    for frame in range(EP["frames"]):
        time = frame / fps
        found = validate_layout(objects_for_time(time))
        if found:
            collisions.append({"time": round(time, 3), "collisions": found})

    report = {
        "duration": EP["duration"],
        "frames_checked": EP["frames"],
        "brand_box": [BRAND_BOX.left, BRAND_BOX.top, BRAND_BOX.right, BRAND_BOX.bottom],
        "minimum_gap_design_px": MIN_GAP,
        "collision_count": len(collisions),
        "collisions": collisions[:500],
    }
    target = ROOT / "review" / "per_frame_brand_collision_report.json"
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({
        "frames_checked": report["frames_checked"],
        "collision_count": report["collision_count"],
        "report": str(target),
    }, indent=2))
    if collisions:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
