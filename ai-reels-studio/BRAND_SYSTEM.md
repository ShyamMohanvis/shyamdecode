# Shyam.Decoded brand system

The canonical settings live in config/shyam_brand.v1.json. Version 1 uses Nirmala UI throughout. Main headlines carry the question or claim. The emphasis role enlarges one key phrase. Labels add meaning only when the main subject needs context. Captions hold at a stable lower position with at most two lines and optional emphasis on the second line. The episode manifest defaults to English display text. The text helper also supports shaped Devanagari when an episode explicitly allows it.

Use dark ink as the foundation and neutral light surfaces when they improve legibility. Blue introduces context, green signals a constructive mechanism, violet marks a change of state, teal carries the next step, and amber lands a takeaway. Coral is for an error or correction. Reserve the highlight color for the active object or phrase. Leave caption contrast independent of the background palette.

Move attention as ideas change. The frame-indexed motion vocabulary defines enter, exit, reveal, connect, transform, dock, emphasize, reframe, settle and hold. Connected events should keep the main object stable across framing changes. Use a hard cut for a new idea and a transformation when the narration describes a change within the same idea. Hold the result long enough to read it. Avoid applying every preset to every scene.

The design canvas is 720×1280 and scales to a 360 px phone check. The config defines safe zones, hero and annotation regions, caption bounds and platform-overlay guides. Inspect actual text at phone width. Avoid relying on small labels to explain the primary relationship.

After speech, allow a nine-frame settle. Reveal @shyam.decode left to right in the center and hold through the 72-frame outro. The handle is the only text. There is no approved sound signature.

## Grading extension v1.1

config/shyam_brand.v1.1.json adds a versioned palette and base grade to the approved v1 typography, safe zones, captions and handle reveal. Use the optional manifest grade_preset entry to point to an episode-local JSON treatment. Each beat gets one treatment. Keep color semantic and choose one primary accent per idea. The GTA preset is episodes/ep003-gta-clipper/review-grade/grade.v1.json.

- Base gradients accept strictly ordered stops between 0 and 1. Linear fields take normalized start/end coordinates. Radial fields use a circular pixel-space radius, and ellipse fields use independent horizontal and vertical radii. Directional lighting can come from the linear field axis or a shaped light pool.
- Light pools specify center, radius, color, opacity and optional normalized travel. Travel is eased within the beat by blending cached endpoint fields in linear light. The edge control sets fractional edge darkening. Blend frames controls an optional crossfade from the previous beat's final field. These are picture-light transitions and do not reschedule the foreground objects.
- Exposure is in stops. Contrast and saturation default to 1. Rolloff compresses upper channel values above linear 0.65. Shadow depth attenuates low luminance. Temperature and tint are signed balance controls. Black and white are normalized linear-light endpoints. Accent and accent amount target a hue with a restrained colored lift.
- The compositor supports straight-alpha local masks, offset contact and ambient shadows, and an optional directional colored rim. Use it selectively for foreground layers. Keep captions on the v1 contrast plate after grading. The outro remains on the original v1 renderer.
- Work is linear sRGB in NumPy float32 for generated fields and local layer blends. Pillow's general scene surfaces are 8-bit, so field and composite boundaries quantize with deterministic spatial dither. The common grade maps the assembled frame back through linear light, then adds fixed fine texture and dither before final quantization. This keeps the noise stable across frames. Avoid raising grain merely to hide codec banding.
- Graded H.264 export uses limited-range BT.709 YUV with BT.709/sRGB primaries and an explicitly tagged sRGB transfer curve. Older ungraded manifests retain their existing export path.
