---
name: prime-codebase
description: Primes the agent with deep codebase understanding by analyzing structure, architecture, documentation, and key files. Use when starting work on Reel Studio, at the beginning of a session, or when orienting before planning or implementing.
license: MIT
attribution: "Adapted from Cole Medin (https://github.com/coleam00/skills), Copyright (c) 2026 Cole Medin. Tailored for Antigravity & Reel Studio."
compatibility: Antigravity agent, Windows / cross-platform PowerShell / Python, Node.js 20+
---

# Prime: Load Project Context (Reel Studio)

## Objective

Build comprehensive understanding of the Reel Studio codebase by analyzing project structure, core architectural layers, entry points, configuration, and state.

## Process

### Step 0: Check External Task Context (Optional)
If a ticket key or task description is provided (e.g. from GitHub Issues, Linear, or user prompt):
- Read the issue description, acceptance criteria, and constraints.
- Frame the rest of the orientation around this goal.

### Step 1: Consult Knowledge Graph (If Present)
If `graphify-out/graph.json` exists in the workspace:
- Query the graph for high-level structure: `graphify query "architecture overview"`
- Read `graphify-out/wiki/index.md` if available for navigation rather than reading raw files.

### Step 2: Analyze Project Structure
Inspect the key directories:
- `reel/src/renderer/`: Pure TypeScript Canvas animation engine (0 bitmaps, 0 Blender).
  - `characters/`: Character anatomy, rigs, clothing, and mudras.
  - `environments/`: Procedural vector backgrounds (palaces, temples, seashores).
  - `props/`: Procedural vector props and cloth interactions.
  - `scenes/`: Scene orchestration, shot timing, camera choreography.
  - `subtitles.ts`: Mobile-safe Devanagari phrase-level subtitle renderer.
- `reel/productions/`: Daily production manifests, scriptural sources, shot breakdowns.
- `reel/renders/`: Rendered frames, audition audio, preview MP4s, master films.
- `reel/distribution/`: Multi-platform metadata and publishing governance gates.
- `reel/scripts/`: Operational scripts for bundling, rendering, QC, and validation.

### Step 3: Check Current State & Configuration
- Check `.env` configuration (ElevenLabs voice IDs, model versions). Never log secret values.
- Check `daily_batch_status.json` for current production day status and governance flags.
- Check git status if running in a git repository: `git status -s`

### Step 4: Output Prime Summary
Produce a concise, scannable briefing:
- **Project Overview**: Purpose, active production day, target episodes.
- **Architecture**: TypeScript Canvas renderer, Playwright frame capture, FFmpeg mastering.
- **Governance Invariants**: `auto_publish: false`, `publish_approved: false`, creative review required.
- **Active Focus**: Immediate task or component under development.
