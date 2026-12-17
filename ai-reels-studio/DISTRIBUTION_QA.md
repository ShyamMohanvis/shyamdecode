# SHYAM DECODE — DISTRIBUTION QA SPECIFICATION
## Version 1.0 — Creative Review, Self-Repair & Release Gates

**Official Brand:** **Shyam Decode** (`@shyam.decode`)  
**Engine Implementation:** `src/distribution/creative_review.py`, `src/distribution/qa.py`  
**Governing Rulebook:** `SHYAM_VIDEO_QUALITY_RULEBOOK.md`, `CONSISTENCY_QA.md`

---

## 1. The 12-Point Automated Creative Review

Every video exported from the studio must pass the automated 12-point inspection before it can advance to publication readiness:

```
[Export Video Master] ──► [Creative Review Inspector]
                                │
   ┌────────────────────────────┴───────────────────────────┐
   ▼                                                        ▼
[Technical Checks]                                  [Editorial & Brand Checks]
1. Full FFmpeg decode                               8. Visual continuity across cuts
2. Contact sheet generation                         9. Exact narration vs script hash
3. Cut boundary frame inspection                    10. Visual repetition audit
4. 360px width text legibility                      11. Comparison to prior approved masters
5. Black frame detection                            12. Centered @shyam.decode outro hold
6. Audio silence & join inspection
7. Audio-caption timing sync
```

### 12-Point Quality Checklist

| Point | Check Name | Target Criterion | Severity if Failed |
|---|---|---|:---:|
| 1 | **Full Decode & Metadata** | Valid H.264/AAC, 1080×1920 (9:16), 30 fps, no stream corruption | `CRITICAL` |
| 2 | **Scene Contact Sheet** | High-resolution grid showing first, mid, and final frames of all beats | `WARNING` |
| 3 | **Cut Boundaries** | Inspect 3 frames before and after every cut; verify no half-rendered glyphs | `CRITICAL` |
| 4 | **360px Legibility Check** | Verify all headline and caption typography is legible at 360px phone check | `WARNING` |
| 5 | **Black Frame Detection** | Ensure zero unexplained dropped frames (max allowable dark frame: 0) | `CRITICAL` |
| 6 | **Audio Gaps & Joins** | No unmotivated silence >500ms; no audible clicks at speech slice joins | `WARNING` |
| 7 | **Audio-Caption Sync** | Burned-in caption cues match spoken words within ±2 frames (66ms) | `WARNING` |
| 8 | **Visual Continuity** | Connected objects maintain color, shape, and semantic identity across scenes | `WARNING` |
| 9 | **Locked Script Hash** | Spoken audio waveform exactly matches approved SHA-256 script hash | `CRITICAL` |
| 10 | **Visual Repetition** | Ensure scene transitions introduce varied layouts (no repetitive card stacks) | `ADVISORY` |
| 11 | **Historical Benchmark** | Luminance, contrast, and loudness adhere to established studio standard | `WARNING` |
| 12 | **Outro Brand Lock** | Centered left-to-right reveal of **`@shyam.decode`** exclusively with 72-frame hold | `CRITICAL` |

---

## 2. Bounded Self-Repair Protocol

When an automated inspection detects defects, the `AutoRepairManager` runs up to 3 bounded repair passes:

```mermaid
flowchart TD
    A["Detect Defects"] --> B{"Pass <= 3?"}
    B -->|Yes| C["Apply Component Repair\n(Re-render Segment or Adjust Audio)"]
    C --> D["Regression Check\n(Did Repair Break Anything Else?)"]
    D -->|Regression Detected| E["Rollback to Known Good"]
    D -->|Clean| F["Re-Inspect 12 Points"]
    F --> G{"All Criticals Cleared?"}
    G -->|Yes| H["Pass Status: QA_READY"]
    G -->|No| B
    B -->|No: Exhausted| I["ESCALATE TO HUMAN EDITORIAL\n(Report Exact Blockers)"]
```

### Strict Escalation Rule
* If a defect cannot be repaired within **3 automatic passes**, the pipeline **must escalate** the issue with exact timestamps and component logs.
* **Prohibition:** The system must never falsely report a passing score or bypass failing release gates.

---

## 3. Platform Distribution Package Standards

| Platform | Title Rules | Caption / Description | Hashtags / Tags | Visuals |
|---|---|---|---|---|
| **Instagram Reels** | 3 candidate headlines | Max 2200 chars, concise problem-solution structure | Exactly ≤ 5 relevant tags | Cover 1 (stack design) |
| **YouTube Shorts** | Exactly 5 titles (each ≤ 100 chars) | Max 5000 chars, verified URLs, Science & Tech (28) | Topic-specific tags | Cover 2 (steps comparison) |
| **Facebook Reels** | 1 native hook line | Direct factual takeaway and link reference | None or minimal | Cover 1 (stack design) |

---

## 4. Release Gate Lifecycle

Every episode follows an immutable state progression:

```
DRAFT ──► QA_READY ──► APPROVED ──► SCHEDULED ──► PUBLISHED ──► VERIFIED
```

1. **`DRAFT`:** Assets generated; technical or editorial blockers remain.
2. **`QA_READY`:** Automated 12-point inspection passed; awaiting human creator sign-off.
3. **`APPROVED`:** Creator has explicitly approved media, caption, claims, cover, and resource.
4. **`SCHEDULED`:** Scheduled via platform dashboard or authorized API for target audience window.
5. **`PUBLISHED`:** Live on-platform with public post ID.
6. **`VERIFIED`:** Public playback, audio sync, and link delivery verified on real devices.
