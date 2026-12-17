---
name: piv-validate
description: Runs Reel Studio's full validation suite — TypeScript checks, distribution tests, code-only renderer verification, audio manifest integrity, and publishing safety gates.
license: MIT
attribution: "Adapted from Cole Medin (https://github.com/coleam00/skills), Copyright (c) 2026 Cole Medin. Tailored for Antigravity & Reel Studio."
compatibility: Antigravity agent, Windows / cross-platform PowerShell / Python, Node.js 20+
---

# Validate: Full Reel Studio Verification Suite

## Objective

Run the comprehensive engineering validation suite for Reel Studio and produce a structured verification report.

## Required Gates & Commands

Run all checks in order. Capture exit codes and output:

### 1. TypeScript Build & Type Check
Validates type correctness of the Canvas renderer, character rigs, and scene scripts:
```bash
npx tsc -p reel/tsconfig.json
```
**Expected**: Exit code 0, 0 type errors.

### 2. Python Distribution & Governance Tests
Validates multi-platform publishing logic, database migrations, SEO engine, and governance blocks:
```bash
python -m unittest discover -s reel/distribution/tests -t reel
```
**Expected**: Exit code 0, 23/23 tests passing.

### 3. Code-Only Renderer Verification
Inspects TypeScript sources and runtime Playwright canvas contexts to guarantee zero bitmap sprites, zero static backgrounds, and 100% vector procedural rendering:
```bash
node reel/scripts/verify_code_only_renderer.mjs
```
**Expected**: Exit code 0, all static AST and runtime tests PASS.

### 4. Audio Manifest & Alignment Integrity
Validates ElevenLabs narration files, 48kHz audio streams, measured alignment timestamps, and subtitle cue bounds:
```bash
python reel/scripts/verify_audio_manifest.py
```
**Expected**: Exit code 0, all audio assets hash-verified, alignment measured.

### 5. Unified Preflight & Validation Command
Executes all gates simultaneously and formats the report:
```bash
python reel/scripts/piv_validate.py
```

## Verdict Rules

The report must categorize the status into one of four distinct states:
- **`PASS`**: All automated gates exited with code 0. Zero errors, zero regressions.
- **`FAIL`**: Any automated engineering check failed (exit code != 0).
- **`INCOMPLETE`**: Required assets or manifests are missing; test suite could not run.
- **`CREATIVE_REVIEW_REQUIRED`**: Technical checks passed, but expressive acting, anatomy, and storytelling clarity await human review.

*A missing test must never count as a pass.*
