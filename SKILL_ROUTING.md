# SKILL_ROUTING.md — Task-Based Skill Discovery & Priority Rules

Instead of loading all 103 `SKILL.md` files into context, agents should query `scripts/skill_router.py` (`./sd route <task_or_workflow>`).

## Conflict Resolution Priority

When instructions overlap between files, resolve strictly in this order:
1. **`.agents/rules/shyam_decode_video_style.md`** (`SHYAM_HYBRID_NAVY_KALLAWAY` standard, spatial grid, publishing & DM rules)
2. **`.agents/skills/`** (Root Shyam Decode custom & workflow skills)
3. **`ai-reels-studio/.agents/skills/`** (Studio production, growth, and `iart-ai/motion-skills`)

---

## Built-In Workflow Routes

| Workflow | Command | Routed Skills |
| :--- | :--- | :--- |
| **Competitor Intelligence** | `./sd route competitor_intelligence` | `shyam-decode-research`, `shyam-decode-viral-intelligence`, `ig-viral`, `ig-audit` |
| **Topic Discovery** | `./sd route topic_discovery` | `shyam-decode-viral-intelligence`, `shyam-decode-research`, `ig-viral` |
| **Hook Engineering** | `./sd route hook_engineering` | `hooks-create`, `ig-reel`, `ig-human`, `shyam-attention-retention` |
| **Audience Retention** | `./sd route audience_retention` | `shyam-pre-script-retention-intelligence`, `shyam-attention-retention`, `ig-reel` |
| **Scriptwriting** | `./sd route scriptwriting` | `shyam-reels-scripting`, `ig-human`, `ig-caption`, `shyam-attention-retention` |
| **Storyboarding** | `./sd route storyboarding` | `video-shotboard-director`, `shot-composition`, `shyam-motion-director`, `motionmaxxing` |
| **Motion Design** | `./sd route motion_design` | `motionmaxxing`, `reel-reanimate`, `shyam-reference-motion`, `no-ai-slop`, `kinetic-typography` |
| **Audio & Caption Sync** | `./sd route audio_caption_sync` | `shyam-audio-editor`, `shyam-sound-qa`, `caption-animation`, `beat-sync-editing` |
| **Visual QA** | `./sd route visual_qa` | `reel-quality-gate`, `shyam-visual-qa`, `shyam-release-gate`, `video-release-qa` |
| **Recursive Improvement** | `./sd route recursive_improvement` | `shyam-self-repairing`, `piv-validate`, `reel-quality-gate` |
| **Performance Learning** | `./sd route performance_learning` | `shyam-self-improving`, `ig-audit`, `shyam-pre-script-retention-intelligence` |
