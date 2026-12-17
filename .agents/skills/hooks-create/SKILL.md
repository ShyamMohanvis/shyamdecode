---
name: hooks-create
description: Author deterministic guardrails, project CLI checks, preflight gates, and pre-commit hooks for Reel Studio. Guarantees non-negotiable invariants (secret blocking, dangerous command prevention, test enforcement) at the tooling layer.
license: MIT
attribution: "Adapted from Cole Medin (https://github.com/coleam00/skills), Copyright (c) 2026 Cole Medin. Tailored for Antigravity & Reel Studio."
compatibility: Antigravity agent, Windows / cross-platform PowerShell / Python, Node.js 20+
---

# Create Guardrails & Hooks: Deterministic Engineering Guarantees

## Objective

Author deterministic guardrail scripts that enforce non-negotiable invariants before tools run, before commits occur, or before production releases finish.

> **Rule vs Hook / Guard**:  
> A *rule* asks the model to comply. A *guard/hook* **guarantees** it at the code layer.  
> If ignoring an instruction causes a security leak, broken render, or unauthorized release, implement a guard.

## Core Reel Studio Guards

1. **Secret & Credential Guard**:
   - Blocks commands or commits reading `.env` keys, private tokens, or credentials in plaintext.
   - Prevents printing environment variable dumps.
2. **Dangerous Command Guard**:
   - Blocks destructive shell operations (`rm -rf`, raw recursive disk removals).
3. **Dependency Protection Guard**:
   - Blocks installation of unapproved heavy dependencies (e.g. Blender, Remotion, moviepy) that violate code-only Canvas architecture.
4. **Test-On-Completion Enforcement (Stop Gate)**:
   - Blocks session or task completion until `python -m unittest discover` and `tsc -p reel/tsconfig.json` succeed.
5. **Publishing Authorization Guard**:
   - Permanently requires `publish_approved == True` with explicit human confirmation token before any network release call.

## Implementation Pattern in Reel Studio

Where an agent harness does not support native lifecycle hooks, implement guards as:
1. **CLI Guard Script**: `python reel/scripts/reel_guard.py <check_type> [args]`
   - Returns exit code 0 to allow.
   - Returns exit code 2 to block (printing exact violation to stderr).
2. **Pre-Commit Hook**: `.git/hooks/pre-commit` (or npm pre-commit script) invoking `reel_guard.py`.
3. **Pipeline Preflight**: Invoked before any batch render or distribution stage in `daily_four.py`.

## Verification Requirement

Never declare a guard active until **both passing and failing cases** have been tested:
1. Provide a benign input -> assert exit code 0.
2. Provide a violating input -> assert exit code 2 and verify clear error message on stderr.
