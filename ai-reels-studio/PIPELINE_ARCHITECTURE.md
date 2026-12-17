# Editorial pipeline architecture and refactoring report

## Baseline audit

I decoded the 38.83-second Viraj refined-outro animatic and inspected actual frames across the hook, rain example, insertion, next-piece step, warning, and outro. Strong choices were the speech-led color cuts, bold typographic hierarchy, one recognizable selected piece, stable caption placement, and restrained handle-only outro. The hook held empty boxes before the payoff, repeated surfaces flattened the middle section, and a few supporting labels were small. The refined reveal still crops through letters during the intentional wipe, then holds a complete handle. None of these observations confers creative approval.

The checked-in overhaul renderer uses a fixed episode configuration, a fixed token timeline, hardcoded speech windows, and educational watermark logic in its legacy path. The newer Viraj version diverged into temporary scripts with independent colors, font choices, timing, shape geometry, and outro logic. The legacy voice paths also include other narrators, so the new workflow uses config/voice.json through its own explicit synthesis command. Existing engine interpolation, Pillow output, FFmpeg encoding, voice HTTP helper, and the editorial intent of the refined outro carried forward. Legacy modes remain available for old artifacts.

| Preserved asset | SHA-256 |
|---|---|
| Episode 001 refined-outro review animatic | 1b1b7e94b773ca24c534af270715a05e63df70c3b854a0206a84ee6333ed1c84 |
| Episode 001 refined-outro preview | c7c3d20de89415211d224ea171bb9b4f2cfee4d21e34263b180dd27a572126c0 |
| Existing publication master | 12d25931a58b7e58e7832e49db2c99597f153cd2703cd1bb2c59c3236223105b |

## Architecture

- config/shyam_brand.v1.json supplies semantic colors, the Nirmala UI hierarchy, layout guides, motion curves, and the standalone handle outro. Latin text uses the local font and Devanagari uses shaped text with a Windows fallback when Pillow lacks RAQM.
- src/overhaul/editorial/timeline.py validates beats, captions, approvals, and object tracks. Stable IDs own motion events across cuts. Render-time duration uses WAV samples rounded to frames, followed by a short settle and the shared outro.
- src/overhaul/editorial/scenes.py implements headline, question, diagram/process, comparison, document, evidence, counter and illustrated compositions. Extend ILLUSTRATIONS with new original geometry when a topic needs it. Use annotation properties, accent roles, framing and object tracks for emphasis and reframes.
- src/overhaul/editorial/speech.py locks to approved Viraj, checks included credits and overage, and caches one provider response by a hash of text, voice, model and settings. A cache hit bypasses synthesis. Originals and timing remain available, and outputs are copied to a versioned episode narration directory.
- src/overhaul/editorial/production.py runs separate workflow commands. The storyboard, representative proof, animatic and export consult explicit approval values. Render never calls voice synthesis. No outro sound is included because none is approved. Audio cue descriptions are storyboard annotations. Design and approve any episode-specific effects before mixing, with listening checks against the voice.
- src/overhaul/editorial/qa.py handles decoded format, duration, black-frame checks and before/at/after contact sheets. The checklist covers listening and creative review separately.

## Repeatable workflow

Run commands from the project root. Use a new episode directory every time.

```powershell
python -m src.overhaul.render editorial init episodes/ep003-topic --script path/to/new_script.txt
python -m src.overhaul.render editorial voice episodes/ep003-topic
python -m src.overhaul.render editorial align episodes/ep003-topic --timing path/to/timing.json
python -m src.overhaul.render editorial storyboard episodes/ep003-topic
python -m src.overhaul.render editorial proof episodes/ep003-topic --start 120 --frames 300
python -m src.overhaul.render editorial animatic episodes/ep003-topic
python -m src.overhaul.render editorial boundaries episodes/ep003-topic --video episodes/ep003-topic/outputs/animatic.mp4
python -m src.overhaul.render editorial publication episodes/ep003-topic
```

Init seeds an editorial brief from the spoken script paragraphs. Review the claims and fill out all nine beat fields before approving the script. After voice generation, listen to the connected take and select its WAV by assigning an episode-relative narration path. Check the provider word cues against the actual audio, author translated phrase captions, and set beat and event frames. The completed manifest contract is config/episode_manifest.v1.schema.json. Update each approval only after user review. Use a new filename with --output for revisions. Use --guides for a storyboard with platform overlays.

## Consistency proof and remaining review

Episode 002 is a short visual sample about cache hits. Its request marker persists through the cut while the visual language changes from a route to a cache cutaway. The decoded comparison uses the actual Episode 001 baseline and Episode 002 output, each at 360 px. It checks hierarchy, meaningful stage changes, stable captions and a centered handle hold. The demo is deliberately silent. It uses the project voice policy but does not claim to demonstrate voice consistency by ear. It cannot advance through the narrated animatic or publication gates.

The library seeds structured beats but does not automatically verify claims, write English translations, or select artwork from script text. Those are editorial decisions. Provider word alignment remains a draft until checked by listening. The current module covers render and structural QA. Perceptual audio quality, caption translation quality, object relationships and creative approval still require the checklist. Episode 001 has not been migrated to the new manifest or rendered again.
