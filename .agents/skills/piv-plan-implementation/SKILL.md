---
name: piv-plan-implementation
description: Creates a comprehensive, context-rich implementation plan through deep codebase analysis and clarifying questions before writing code. Use when planning an engineering feature, bug fix, or pipeline modification in Reel Studio.
license: MIT
attribution: "Adapted from Cole Medin (https://github.com/coleam00/skills), Copyright (c) 2026 Cole Medin. Tailored for Antigravity & Reel Studio."
compatibility: Antigravity agent, Windows / cross-platform PowerShell / Python, Node.js 20+
---

# Plan: Implementation Planning (Reel Studio)

## Objective

Transform a feature request or bug report into an atomic, context-rich implementation plan that enables one-pass implementation success without thrashing.

**Core Invariants (Non-Negotiable):**
1. **100% Code-Only Rendering**: Canvas vector drawings only. Zero character bitmap sprites, zero static full-frame PNG backgrounds, zero Blender/Remotion, zero AI slideshow generation.
2. **Audio Alignment Integrity**: Measured word/phoneme alignment where supported. Never mislabel heuristic timestamps as verified alignment.
3. **Safe Mobile Bounds**: Subtitles must reside inside Instagram Reels / YouTube Shorts safe band ($X \in [130, 870]$, $Y \in [890, 1430]$).
4. **Artistic Separation**: Technical QC (exit 0) does not imply Artistic Approval. Expressive acting and anatomy require human review.
5. **Publishing Safety**: `auto_publish = false` permanent. No public release from technical QC alone.

## Planning Process

### Phase 1: Feature Understanding
- Identify user value and core problem being solved.
- Classify: New Capability / Enhancement / Refactor / Bug Fix.
- Assess complexity: Low / Medium / High.
- Map affected systems (`src/renderer`, `distribution`, `scripts`, `renders`).

### Phase 2: Codebase Intelligence Gathering
- Inspect related files and existing implementation patterns.
- Locate test suites and verification scripts for the affected area.
- Check typescript definitions (`src/renderer/types.ts`) and contracts.
- Check existing governance flags in `daily_batch_status.json`.

### Phase 3: Clarify Ambiguities — GATE
**Stop and ask before writing code:**
- If any design decision, interface shape, or edge case is ambiguous, ask in one cluster (3-6 questions maximum).
- Provide a **recommended default** for each question.
- Do not guess silently on breaking interfaces or architectural boundaries.

### Phase 4: Strategy & Architecture
- Specify file modifications and exact line/symbol changes.
- Identify potential regressions and how they will be detected.
- Determine required test cases (unit test, visual test, type check).

### Phase 5: Step-by-Step Task Breakdown
Break the work into small, atomic tasks:
- **Task N**: `[Action]` `path/to/file`
  - Specification: Exact change to make.
  - Verification Command: Command to run to verify *only this task*.
  - Gotchas: Edge cases or pitfalls to avoid.

### Phase 6: Plan Documentation
Save the completed plan to `<appDataDir>\brain\<conversation-id>\<feature>-plan.md` or a project tracking document before starting execution.
