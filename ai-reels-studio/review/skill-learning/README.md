# Skill learning

Use the canonical definitions under .agents/skills or the generated Claude copies. Invoke shyam-self-improving after a meaningful task and shyam-self-repairing when a defect is reproducible. Proposal-only is the default. The task-end rule is part of AGENTS.md and runs within the active task.

Run python -m tools.skill_learning --help for the local incident recorder. Supply a stable SHA-256 incident signature and an evidence digest from sanitized evidence. Keep redacted supporting material in the incident record when useful. Candidate entries require a maintenance session digest. Use the same session digest throughout that session. The recorder refuses duplicate candidate hashes, unchanged blocked incidents and attempts beyond two per incident or session. An uneventful task can finish with NO_CHANGE and creates no incident file.

The Python maintenance helper supports one stale existing Claude mirror file at a time for an explicitly authorized production skill. It checks the source lock, expected preimage and full package equality, and restores the previous bytes if validation fails. Mechanical canonical edits and reference fixes remain proposals for owner review. There is no automatic maintenance hook. The local selector and file lock coordinate cooperative callers. They do not restrict arbitrary writes or authenticate owner consent.

An interrupted writing process can leave an empty .writer directory. Confirm the writer has stopped and inspect its files before clearing the lock. Preserve unknown edits and handle a rollback conflict manually.

## Reuse validated lessons

At task start, query one category, canonical skill, and project context with python -m tools.skill_learning retrieve CATEGORY SKILL CONTEXT. Optionally filter by --defect KIND. Results contain up to five advisory checks and their incident, candidate, evidence and validation digests. Skill or incident changes suppress stale entries.

At task end, record the candidate and review the actual baseline, candidate, negative and holdout evidence. To index the reviewed result, run python -m tools.skill_learning lesson CATEGORY SKILL CONTEXT DEFECT SIGNATURE "SANITIZED CHECK" VALIDATION_SHA256 STATUS. Use VALIDATED, REJECTED or OBSOLETE. Retain sanitized proof separately so its digest is reviewable. The helper records the caller's review decision. It does not independently authenticate that review or authorize changes. Use identical scope terms for future tasks and keep commands, private data, and unapproved semantic changes out of advisory checks.
