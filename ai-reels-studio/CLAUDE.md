@AGENTS.md

# AI Reels Studio - Instagram Reels Production System

## Project Overview
Build a complete, reusable, free-first Instagram Reels production system for AI-related content with an animated presenter, Hinglish narration, motion graphics, and automated rendering.

## Target Specifications
- **Format**: Vertical 9:16 Reel (1080 × 1920)
- **Frame Rate**: 30 FPS
- **Duration**: 25-40 seconds
- **Language**: Hindi + English (Hinglish)
- **Output**: MP4 (H.264 + AAC)

## Reference Video Analysis
Located at: `reference/reference_reel.mp4`
- 35.1 seconds, 720×1280, 30 FPS
- Key elements: Consistent 3D avatar presenter, pastel gradient background, bold typography with accent colors, software demonstrations, kinetic text, number animations, UI cards

## Technology Stack
- **Animation**: Motion Canvas + TypeScript
- **Character**: SVG + CSS animation
- **Voice**: Kokoro TTS (tested for Hindi/Hinglish)
- **Lip Sync**: Viseme timing with audio-based fallback
- **Audio**: FFmpeg
- **Quality Control**: Python + FFprobe
- **Research**: Web search/API adapters

## Project Structure
```
ai-reels-studio/
├── CLAUDE.md
├── .claude/
│   ├── skills/
│   └── agents/
├── reference/
│   └── reference_reel.mp4
├── brand/
│   ├── brand-kit.json
│   ├── avatar/
│   ├── fonts/
│   └── graphics/
├── content/
│   ├── research/
│   ├── scripts/
│   └── storyboards/
├── src/
│   ├── avatar/
│   ├── components/
│   ├── scenes/
│   ├── templates/
│   ├── audio/
│   └── rendering/
├── assets/
│   ├── music/
│   ├── sfx/
│   └── icons/
├── output/
│   ├── drafts/
│   ├── renders/
│   ├── thumbnails/
│   └── captions/
└── scripts/
```

## Execution Phases
1. **Phase 0** - Environment Audit ✓
2. **Phase 1** - Reference Analysis (in progress)
3. **Phase 2** - Technical Architecture
4. **Phase 3** - Skill & Workflow Setup
4. **Phase 4** - Brand & Character
5. **Phase 5** - First Production Template
6. **Phase 6** - Audio Integration
7. **Phase 7** - First Original Reel
8. **Phase 8** - Quality Audit
9. **Phase 9** - Reusability

## Current Status
- Environment audit complete
- Reference video analyzed (35.1s, 720×1280, 30fps)
- Motion Canvas skills available
- RTX 3050 4GB GPU detected
- FFmpeg/FFprobe available
- Node.js 26.13.0, Python 3.15.2

## Next Steps
1. Complete reference video analysis
2. Extract design system from reference
3. Set up Motion Canvas project
4. Create animated avatar system
5. Build first scene template
