# ShyamDecoded Episode 001 - Final QA

## Publication outputs

- `ShyamDecoded_Episode001_FINAL.mp4`
- `ShyamDecoded_Episode001_Cover.png`

The episode package contains exactly one new publication MP4. Existing source,
proof, animatic and brand-animation files remain as intermediates.

## Technical validation

- Resolution: 1080 x 1920
- Aspect ratio: 9:16
- Frame rate: 30 FPS
- Frames: 1440
- Duration: exactly 48.000 seconds
- Video: H.264 / yuv420p
- Audio: AAC, stereo, 48 kHz
- Final mix level: -27.2 dBFS mean, -4.8 dBFS maximum
- Full FFmpeg decode: PASS
- 360 x 640 muted phone preview: full 48-second decode PASS

The final video contains burned-in captions and the existing synchronized
Hinglish narration/SFX mix.

## Recursive visual review

The final 3-second sequence was rendered first and inspected at 360 px at
31 time points separated by 0.1 seconds. The recap objects converge into
`SHYAM.DECODED`, the tagline appears beneath it, and `@shyamdecoded` appears
as a separate centered line with a clean cyan underline.

The complete lockup is visible before 2.5 seconds and holds through the final
frame. The 360 px full-episode keyframe sheet was also reviewed for caption
clearance, phone-safe text, token continuity and outro readability.

Internal defects corrected:

- Enlarged the tagline and separate handle line.
- Completed the complete lockup earlier to increase final hold time.
- Suppressed ordinary narration captions during the brand outro.
- Preserved the redesigned token-selection and reply continuity.

## Remaining approval and voice status

- Three ElevenLabs audition clips were generated and validated.
- Liam was selected as a pragmatic provisional voice for the final rebuild
  because no human voice-selection response was available.
- The reusable voice configuration is stored in
  `config/voice_elevenlabs.json`; the API key is only in the gitignored `.env`.
- Human listening, pronunciation and final narration approval remain pending.
- No perfect pronunciation or creative approval is claimed.
