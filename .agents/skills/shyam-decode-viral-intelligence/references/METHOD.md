# Evidence and ranking protocol

## Research scope
AI agents/automation, free and open-source tools, Claude Code/Codex/skills, content and video production, original practical experiments, actionable tech updates. No unrelated mythology, celebrity gossip, income hype or AI news without a demo. Proposed allocation: 25/20/20/15/15/5 percent respectively. Treat as a hypothesis, not audience data.

## Collection rules
For each of 25 handles, review public data through a permitted source or user-provided observations. Record exact Reel URL, published date, observation time, metric definition (views or plays, separately), count and source URL. Use timezone-aware ISO timestamps. Never infer reach, retention, shares, saves or conversion for competitors from public views. Missing values are blanks, not zero. Exclude ads, pinned-only ordering, duplicates, reposts and collaborations where not comparable; log reason. If source is blocked, do not bypass. Do not collect personal commenter identities; summarize only aggregate questions if permitted. Keep historical registry separate from fresh observations.

## Local scorer
For each latest eligible observation, compare to other reels from the same handle and metric definition in the same age bucket (2–7, >7–14, >14–30 days). Require at least eight distinct baseline reels, exclude the candidate, and use observations from within 24 hours of candidate observation time. The supplied script uses the latest row per URL and requires counts > 0 for baseline. Under 48 hours: too early; over 30 days: stale. This is an age-bucket approximation, not controlled lifetime data. Store daily snapshots separately if velocity is needed; no extrapolation. Ratio = views / median baseline. >=10 breakout, >=5 high, >=3 promising, else normal. Ratios can be unstable at low counts; flag baseline median <1000, and use absolute counts alongside ratios. Unscored if insufficient data. Sort by ratio, then absolute count. Human/agent prioritization must additionally consider topical fit and feasibility. No attempt to assign universal rank from sparse data.

## Research priorities
Ranked list is a curated starting order. Each week review median views across a uniform recent cohort, outlier frequency, verified demos and brand fit. Prefer 12–20 comparable reels per account; state sample counts. Don't claim all 25 are the most viewed globally. If data completeness differs, publish measured-only subset and coverage. Current sample evidence is historical/third party. No claim that these are live numbers.

## Own analytics loop
Use only your own Insights/authorized exports. Capture 24h, 72h and 7d snapshots with cohort size and post duration. Track first-three-second retention or skip rate if available, average watch time and normalized watch ratio (may exceed 100% for loops), completion if available, shares/saves per 1K views, follows per 1K views and verified resource conversions. Keep denominator explicit. Compare matched age, topic and duration. Change one primary variable per controlled test where feasible; do not attribute correlation to causation. Retain failed experiments. No fabricated results or guaranteed growth.
