# Consistency QA checklist

## Technical

- [ ] Full decode, expected codec, aspect ratio, resolution, 30 FPS, frame count, and duration.
- [ ] One expected soundtrack. Verify waveform alignment from decoded audio at the opening, several cuts, and the closing cue.
- [ ] Check unexplained black frames and invalid or skipped frame indices.
- [ ] Confirm publication and older candidate files retain their hashes.

## Visual

- [ ] View every cut immediately before, at and after. Check stable object identity, direction and scale.
- [ ] View at 360 px wide with and without overlay guides. Check headline, caption, annotation and handle widths and contrast.
- [ ] Compare typography, semantic colors, meaningful object changes and hierarchy across episodes.
- [ ] Check that education is unbranded and the outro contains one centered handle with a readable hold.

## Audio

- [ ] Verify approved voice, source audio and credits. Preserve raw provider output.
- [ ] Listen to every sentence for missing or repeated words, pronunciation, code-switching, unnatural pauses, clipping and muffling.
- [ ] Measure loudness and peak. Check effects balance by listening when effects are approved.
- [ ] Validate captions against spoken words and avoid stranded short fragments.

## Creative

- [ ] Check hook, takeaway, pacing, motivated cuts, variation, and phone-size comprehension.
- [ ] Check topic-specific illustrations for accuracy and label conceptual examples where needed.
- [ ] Record actual user approvals separately for script, voice, storyboard, proof and animatic. Log any failed checks and corrections before proceeding.
