---
name: rules-check-drift
description: Compares project steering rules with changed Shyam.Decoded code and approval gates.
---

# rules-check-drift

Read AGENTS.md and the affected implementation. Verify each changed path and invariant against observed behavior. Use the scoped file inventory when Git history is unavailable. Report only false statements, drifted pointers and durable rules actually introduced by the change. Propose the smallest correction; edit the rules file only within the current request.

Follow project AGENTS.md and the current user scope. Keep external actions and release approvals separate.
