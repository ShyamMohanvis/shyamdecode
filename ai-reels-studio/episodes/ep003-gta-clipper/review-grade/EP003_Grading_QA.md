# EP003 | Graded proof QA

## Defects and corrections

- V2 used largely uniform dark fields. The revised problem beat uses a warm directional pool over midnight ink. Detection uses cyan peaks on indigo/violet. Conversion moves from violet into warm magenta. The result uses neutral light and a mint success accent.
- The crop and export shared similar shadow values with surrounding areas. Local linear-light contact shadows and a narrow colored rim now separate the video layers. The result remains the same two-second hold.
- A common grade could lower text contrast. Main type stays off-white where appropriate, and the caption plate is applied after the common grade. Compared decoded frames at 360 px for headlines, captions, peak timestamps and crop labels.
- The first mux exposed the BT.709 matrix but left transfer and primaries missing in FFprobe. The H.264 VUI was corrected without re-encoding the graded candidate. The shared command now writes and checks all four tags.

## Verification

- H.264, 540×960, 30 FPS, exactly 300 frames and 10.00 seconds. Full decode and automated black-frame check passed. Primaries and matrix BT.709, transfer IEC 61966-2-1 (sRGB), limited range.
- Inspected decoded comparisons, including shadows, cyan timeline, transition framing and the held export. No obvious banding, crushed background patches, severe clipping or unexpected exposure flicker was visible in those samples. Fine banding may vary with player, screen and platform transcoding.
- A fixed empty-side patch at 180 px moved by at most 0.97 RGB code values per frame across the first two shots and stayed constant in the last shot. The largest within-beat change was 7.26 codes during the intentional seven-frame field transition. At the result cut it rose 13.80 codes. This is a deliberate cut from magenta to neutral light.
- Across all decoded 180 px RGB frames, 0.223% of individual channel values were zero and 0.359% reached 255. These counts include the original simulated footage and graphics and do not indicate clipped gradient highlights. Sampled shadow ramps retained multiple decoded levels. The final result requires a creative playback review.
- Quarter-second sheet uses the nearest 30 FPS frame for each requested instant, from 0.00 through 9.75 seconds. V2 and the earlier proof and Episode 001 master were preserved. Proof is silent and contains no logo, watermark or outro. No narration or full-episode render was made. This is the same local simulated detector demonstration, and no SharkyClips execution is implied.
