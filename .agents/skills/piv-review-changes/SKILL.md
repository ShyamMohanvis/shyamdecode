---
name: piv-review-changes
description: Performs technical code review on modified files for bugs, security risks, code-only rendering violations, and mobile safe zone compliance before committing.
license: MIT
attribution: "Adapted from Cole Medin (https://github.com/coleam00/skills), Copyright (c) 2026 Cole Medin. Tailored for Antigravity & Reel Studio."
compatibility: Antigravity agent, Windows / cross-platform PowerShell / Python, Node.js 20+
---

# Code Review: Pre-Commit Quality Gate (Reel Studio)

## Objective

Perform rigorous technical code review on modified files to verify logic correctness, secret safety, and adherence to Reel Studio's rendering standards.

## Review Principles

1. **Simplicity & Intention**: Every line must justify its existence.
2. **Code-Only Vector Invariant**: Never allow bitmap asset loading, HTML `img`, canvas `drawImage`, or external renderers.
3. **Typography & Layout**: Devanagari text must use proper font scaling and bounding-box containment within mobile safe zones ($X \in [130, 870]$, $Y \in [890, 1430]$).
4. **Artistic Baseline Reference**: Procedural art must honor the quality baseline set by the Krishna code-only prototype (`krishna_code`).

## Review Checklist

For every changed file:

### 1. Code-Only Rendering Checks
- [ ] No `drawImage()` calls in canvas drawing routines.
- [ ] No `.png`, `.jpg`, `.webp`, `.svg` asset file imports in `src/renderer/`.
- [ ] No Blender, Remotion, or image-to-video dependencies.
- [ ] All shapes, mudras, anatomy, and backgrounds rendered via procedural vector paths.

### 2. Logic & Runtime Safety
- [ ] Off-by-one errors in frame counters ($30\text{ fps}$, duration calculations).
- [ ] Subtitle timestamp bounds ($start\_sec \le currentTime \le end\_sec$).
- [ ] Type contracts and interface compliance.
- [ ] Safe array indexing and null checks.

### 3. Security & Governance
- [ ] Zero exposed API keys, tokens, or plaintext credentials.
- [ ] `auto_publish` remains explicitly `false`.
- [ ] `publish_approved` remains explicitly `false`.
- [ ] No destructive deletion commands (`rm -rf`).

### 4. Verification
Run targeted tests or type-checks on changed files before approval:
```bash
npx tsc -p reel/tsconfig.json
```

## Report Format

```markdown
### Code Review Report
**Files Reviewed:** <count>
**Status:** APPROVED | CHANGES_REQUESTED

#### Findings
- **Severity**: CRITICAL | HIGH | MEDIUM | LOW
- **File**: `path/to/file.ts:line`
- **Issue**: Short description
- **Remediation**: Recommended fix
```
