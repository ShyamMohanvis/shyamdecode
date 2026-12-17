---
name: shyam-attention-retention
description: Plan, direct and independently review Shyam Decode adult technology reels using CoComelon-inspired familiarity, meaningful novelty, rhythmic cues, clear cause-and-effect, payoff and empirical iteration. Activate before script approval, storyboard, render and final QA; use for tutorial, reveal and workflow showcase. Never infer retention from motion or override reel-quality-gate.
---
# Attention and retention — production skill

## Trigger and contract
Use whenever creating, repairing, auditing or comparing a Shyam Decode reel. Pair with `shyam-decode-viral-intelligence` (for competitor outlier research, international transfer, and Kallaway hook critique) and read the actual brand bible, approved narration, source assets, existing renderer and `qa/reel-quality/policy.json`. Read `references/principles.md`, `references/motion-and-story.md`, `references/integration.md` and `references/review.md` as needed. The existing production/security/QA policies take precedence. Preserve warm cream/red editorial identity, original approved Hinglish VO, no avatar, no ghost type; a script change needs approval and a new audio/evidence audit. Do not install new paid services. Do not copy CoComelon IP, sounds, children's visual style, or attempt to induce compulsive viewing.

## Workflow: DECODE
1. **Demonstrate**: establish an adult audience task and a tangible, verified result early. Identify what the footage really proves. Freeze baseline media and QA policy before edits.
2. **Establish**: use familiar brand cues, one clear visual focal point, conversational narration and a short, explicit viewer promise.
3. **Curiosity**: ask a specific answerable question. Plan small payoffs and resolve every open loop before CTA. No bait or fictitious scarcity.
4. **Operate**: reveal action → visible response → explanation in order. Plan an annotated beat timeline; sync actual speech and meaningful visual events. Build evidence-led motion; slow down to read proof.
5. **Deliver**: prove outcome, recap reusable step, and one clear, authorized CTA. No unsupported automation, numbers or free-access claims.
6. **Extend**: finish a complete sentence and offer a helpful next step. Record audience hypotheses; use genuine matched analytics, not repeated cosmetic renders.

## Required artifacts per episode
- `attention_plan.json` using `fixtures/plan_template.json`: timing, goals, evidence references, open loops, changes, caption/VO alignment strategy, hold reasons, CTA.
- `attention_review.json` based on `references/review.md`: separate reviewer checks tied to exact encoded file SHA-256, timecodes, and evidence. Keep unknowns unknown.
- Run `python .agents/skills/shyam-attention-retention/scripts/attention_check.py validate --plan attention_plan.json --out attention_plan_report.json` before render and again after reconciling plan to final footage.
- Compare plans for structural improvements with `compare`; actual media and existing `qa.py release` decide technical/release eligibility. The plan checker does not authenticate screenshots, captions or claims. Never submit its PASS as substitute for any QA V2 review gate.
- Read `references/experiments.md` for audience experiments. Log what actually happened, including negative findings and non-comparable variants.

## Stop rule
Keep baseline immutable, repair production source, rerender, independently review actual encoded file, and run existing QA kit. Up to three repair attempts; stop and escalate missing evidence, audio listening or analytics. No intermediate delivery unless asked. No publish or live DM tests without authorization. Only a verified improvement is an improvement; a PASS on a newly supplied review is verification, not causal evidence. No claim of perfection.
