---
name: piv-review-changes
description: Reviews a scoped source or episode change for correctness, regressions and unsupported quality claims.
---

# piv-review-changes

Read changed files in context and check their callers. Compare decoded before/after at matching event frames, including both scene boundaries. Check that protected hashes and gate states still match. Use a Git diff only inside a Git worktree; otherwise use the local change inventory, baselines and hashes. Record each reproduced finding, location, severity and test in the episode repair log.

Follow project AGENTS.md and the current user scope. Keep external actions and release approvals separate.
