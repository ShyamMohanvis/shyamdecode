# Local scene repair evidence

Work at the project root. Start from the exact review cut and its approved inputs. The current EP002 source is the narration-only CodeGeeX excerpt in episodes/ep004-open-ai-tools/sound-review-v3/A.mp4, 302 frames at 30 fps. Stage names and folder numbers are historical; read the cut-specific metadata.

1. **Prime.** Read AGENTS.md, the episode manifest, the relevant domain skill and the owner of the affected drawing or sound. Record baseline hashes, intended action, and local and global frame numbers.
2. **Plan.** Show the defect in a decoded frame or sample. Give one measurable target and identify which pixels, audio samples or events should remain identical.
3. **Implement.** Change the smallest responsible component and render only the affected segment into a new path. Preserve locked inputs. Record attempted repair number, files and frame interval.
4. **Validate.** Run the focused command in the domain skill. Run the suite and the EP002 proof validator below when reviewing this proof. For another episode use its own cut, EDL, manifest and anchors; the EP002-specific results only cover this proof.
5. **Review.** Compare before/after at the same narrative events, including neighboring frames at 360 px. Save old/new measurements and source hashes. Inspect continuous motion when claiming motion quality. Listen before claiming clarity or naturalness. Unavailable perceptual judgments are NOT VERIFIED.
6. If a technical criterion fails, record why and return to its owning component. Stop after three meaningful attempts on that defect. Report outstanding problems as BLOCKED or CREATIVE_REVIEW_REQUIRED, preserving the best private candidate and the prior version.

```powershell
python -m unittest discover -s tests -v
python scripts/validate_cole_review.py
```

For a scene change, inspect the actual affected source, rendered geometry and decoded region. Detecting arbitrary changes in meaning, branding, factual accuracy or object identity across novel artwork requires evidence tied to that scene. Treat any missing evidence as an open gate.
