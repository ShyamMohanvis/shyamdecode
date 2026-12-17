# Episode 001 Blue Editorial animatic QA

**Review status.** Technical checks passed. The complete animatic is ready for creative review. Human voice and final publication approval are pending.

The 145.772-second blue Reel was the sole creative reference. This animatic uses original Python-drawn graphics, the existing narration script and Liam recording, and the final phrase cue file. Educational frames F0000–1364 use no channel mark. The final 2.5 seconds run the existing animated outro with the wordmark, tagline and handle. Ordinary subtitles stop at F1365.

## Timeline integration

The standalone V3 used the narration slice starting at 17.600s. Its local frames map to episode frames by adding 528. Its model-context reveal maps to F565, the candidate group to F569, and its F113 dock to **F641 (21.367s)**. This is the single dock in the shared timeline, replacing V8's F642 and the historical master's approximately 23.20s visual event. The original output caption spans the dock. There is no timing stretch. The full 37-frame V3 result hold is retained, and the same token remains in the reply until the next cycle.

Compared decoded frames around context emergence, the 21s shot boundary, the dock, the old 23.20s dock, the repeat at F750, and the outro boundary. The first token retains ID `reply-01`. The count advances from zero to one once, preserves one through F769, and reaches five by the answer page. After the initial review, rerendered only 17.50–29.50s to make the context fade and the later words travel continuously into their text positions. Spliced the corrected pictures into the animatic and copied its audio stream. The complete final file was decoded and the sheet regenerated.

## Shot-by-shot review

| Shot | Decoded visual finding |
| --- | --- |
| S01 · 0.00–3.50s | The headline asks a concrete question from frame zero. The three-line paper reveal gives a quick answer. The initial paper has a short lead before its first large word. |
| S02 · 3.50–7.00s | The prompt travels conceptually into the model through a single arrow. The prompt text remains large. |
| S03 · 7.00–10.50s | The same phrase appears as separate pieces and the middle piece shifts down. This is illustrative tokenization rather than a claim about a specific tokenizer. |
| S04 · 10.50–14.00s | One large whole-word example contrasts with two word pieces. The stable layout supports both subtitle phrases. |
| S05 · 14.00–17.50s | Reuses the established prompt layout as the example setup. Prompt geometry carries into S06. |
| S06 · 17.50–21.00s | Prompt becomes model context without losing its text, the connector introduces candidates, and secondary choices withdraw before travel. The fixed camera keeps the handoff easy to follow. |
| S07 · 21.00–25.00s | The chip arrives continuously, docks once and retains its one-token state through the historical dock time. The longer hold after the output phrase is a creative pacing decision for review. |
| S08 · 25.00–29.50s | The original AI tile moves within the expanding reply sheet. Later words land in reading order. F769/F770 show the next word retaining its place as the counter advances. |
| S09 · 29.50–33.50s | A deliberate scale cut turns the accumulated tokens into a large answer page, retaining the same sentence. |
| S10 · 33.50–38.00s | A clearly labeled example claim earns a coral correction. The warning color is confined to the incorrect claim’s verdict. |
| S11 · 38.00–43.00s | A single evidence sheet reveals source, date and cross-check sequentially. Supporting questions are smaller than the action labels. |
| S12 · 43.00–48.00s | A four-part recap leads into the existing logo animation at F1365. The completed lockup and exact handle are legible at the end, with no ordinary subtitle overlap. Confirm final hold length during playback review. |

## Separate technical and listening findings

- **Technical:** 540 × 960, 30 FPS, 1,440 decoded frames, exactly 48 seconds of H.264/yuv420p video and 48 kHz stereo AAC. Full audio and video decode passed. All ten Python tests passed, including deterministic state and segment audio.
- **Narration alignment:** The existing mastered ElevenLabs Liam mix was reused and the scheduled dock cue followed F641. No voice regeneration or API credits were used. Decoded audio correlated 0.99971 with the scheduled source. Integrated loudness was −16.37 LUFS, true peak −1.75 dBTP. Captions use the existing phrase times. Their layout is held stable during each cue.
- **Listening:** Pronunciation, intelligibility and conversational Hinglish delivery were not independently assessed by ear. There is no evidence from these tests to recommend a replacement or flag specific spoken words. Voice approval remains pending.
- **Preservation:** Approved master SHA-256 is unchanged. No 1080 × 1920 publication export was made. The animatic is the only delivered video from this stage.

[Contact sheet](Episode001_Animatic_ContactSheet.png) · [Frame-indexed integration record](Episode001_Timeline_Integration.json)

