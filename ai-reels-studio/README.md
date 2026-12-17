# AI Reels Studio

Episode 001 is a 48-second Hinglish explainer about how ChatGPT builds a reply.
The publication package contains the final MP4, vertical cover, and an SRT
with the same timing as the burned-in captions.

## Rebuild Episode 001

Use Windows 11, Python 3.12+, the Windows Arial Bold font, and FFmpeg and
FFprobe on PATH. Run these commands from the studio directory.

```powershell
py -m pip install -r requirements.txt
py -m unittest discover -s tests -v
py -m src.overhaul.render --captions --audio-offset 0 --audio-file audio\episode_001_eleven_final_loudnorm.wav --caption-file review\captions_final.json --crf 18 --output ShyamDecoded_Episode001_FINAL.mp4
py -m src.overhaul.captions --from-cues review\captions_final.json --output ShyamDecoded_Episode001_FINAL.srt
py -m src.create_cover
py -m src.overhaul.safe_layout_audit
py -m src.validate
```

Omit `--captions` and choose another filename for a clean master.
Use `--width 720 --height 1280` for a smaller export. The renderer runs on
CPU and reuses the existing normalized mix. Regenerating narration requires
the corresponding voice service and is optional.

The brand components live in `src/overhaul/brand.py`.
`py -m src.overhaul.export_brand` exports vertical, square, ProRes
transparent, and PNG brand assets. The v1 and v2 project bundles and exports
are in `deliverables/episode_001_redesign`.

## Motion Canvas editor

Use Node.js 20.19+, 22.13+, or 24+, and Chrome for headless exports.
Run `npm ci` and `npm run studio` to verify the local tools.
`npm run check`, `npm run lint`, and `npm run build` validate the project.
`npm run dev` opens the local editor.

`npm run reel -- --topic "Your AI topic"` creates an editable draft and an empty
research template under `output/drafts`. Edit the storyboard and render it with
`npm run reel -- --slug your-ai-topic --validate`.
Set `narrationAudio` to an absolute path or a path relative to the storyboard
to include a narration track. An empty value exports a silent draft.

## Review status

See `ShyamDecoded_Episode001_QA.md` for release notes and `qa/validation.json`
for the technical checks. Creative approval and pronunciation review on a phone
remain pending.
