# Skill evolution operating contract (proposed v1)

Install at `review/skill-learning/OPERATING_CONTRACT.md` only with owner authorization. This is a policy for the agent, not an OS-enforced sandbox. Existing project rules and actual permissions remain authoritative. If conflicting, stop and report. Default mode is `proposal-only`. The owner may enable `limited-maintenance` for the explicit allowlist below, independently of any paid or external-action authorization.

## Triggers and limits
- Retrospect after a meaningful completed task, actual owner correction, or verified QA failure; no background activity, schedules, or model calls implied.
- No new evidence = no changes. Repeated identical blockers = no retry until prerequisite changes.
- At most two materially distinct candidate attempts total per incident and maintenance session, one writer, one transaction at a time. No self-recursion, chained agent launches, unbounded retries, or paid usage without separate authorization. Prefer targeted tests before full verification.
- Review all 86 existing project skills as eligible for proposals; automatic edits are not a blanket grant. New skills, third-party code, user-global, parent-workspace and system-managed files are outside automatic mutation scope.

## Limited-maintenance allowlist
Only project-owned, explicitly allowlisted canonical skills and their generated mirrors: deterministic spelling/formatting corrections that do not alter meaning, confirmed local reference path corrections, and regeneration of drifted mirrors when the canonical source is independently verified. No new executable scripts or dependencies in automatic mode. Update lock records only for reviewed, authorized changes. Anything ambiguous is proposal-only.

## Never auto-change
Security/approval controls, provider boundary, cost/billing limits, credentials, sandbox or native agent settings, verifier logic/test oracles, meta-skills/this contract, routing semantics, skill trigger descriptions, creative policy, brand/voice configuration, approved assets or masters, episode approvals, distribution or external actions. Do not write secrets or raw private logs into learning records. Do not claim approvals, provenance or native enforcement from agent text or self-editable files. Owner approval must use the project's real approval process.

## Evidence and transactions
Record actual before/after results for the same acceptance criteria; do not add tests solely to validate the proposed implementation. Freeze at least one independent holdout and negative case before editing. Never optimize vanity metrics or treat one reel's views as causal evidence. Creative and model-dependent outcomes require appropriate human or runtime evaluation. Offline PASS cannot stand in for live skill activation, speaking identity, creative approval or agent-native enforcement.

Resolve paths relative to the actual project root, check Windows case-insensitive collisions, reject traversal and reparse-point/symlink escapes, avoid the `reel` junction. Snapshot exact touched files (including lock and mirrors) into an authorized recovery location outside the mutation scope and hash them. Record which files existed and were absent. Check preimage hashes before applying; use recoverable writes and abort on unexpected concurrent changes. Roll back only the transaction's own files, never unrelated edits or whole repo. If rollback cannot safely complete, stop and report.

Reuse `python tools/verify_cross_agent.py` and existing `tools/sync_claude_skills.py`; inspect actual flags and lock-generation procedure before invoking. Do not edit test assertions to turn failures green. Run two clean full offline verifier passes only after relevant infrastructure changes, and verify source-state equivalence with the declared scope. Reports are evidence, not permission. Generated audit reports may be excluded from the frozen source hash if documented.

## Incident record schema (one record per incident, sanitized)
Suggested location: `review/skill-learning/incidents/<incident-id>.json`. Use unique IDs; update state with versioned history and preserve prior failed evidence. Record these fields:
- incident_id, created_utc, updated_utc, task_id, agent, agent_version
- canonical_skill_path, observed_skill_path (null if unknown), activation_evidence
- root_cause_signature, failure_category, expected, observed, evidence_refs
- baseline_hashes, proposed_diff_path, allowed_scope, owner_approval_ref (null if absent)
- acceptance_criteria, positive_cases, negative_cases, holdout_cases, actual_results
- attempts, rollback_path, rollback_status, final_hashes, verifier_runs
- status, limitations, next_action

Statuses: NO_CHANGE, PROPOSED, APPROVAL_REQUIRED, VALIDATED, APPLIED, ROLLED_BACK, BLOCKED, NOT_VERIFIED. A VALIDATED proposal is not yet APPLIED. Never fabricate a result. The record is an audit trail, not an independent authorization boundary.
