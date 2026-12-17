---
name: skills-create
description: Creates or refactors a task-specific Codex skill with concise triggers, evidence and selective references.
---

# skills-create

Read references/skill-standards.md for design guidance. Use references/creating-skills.md for a new skill or references/refactoring-skills.md for a refactor. Use templates/SKILL.template.md as optional structure. Put the local skill in .agents/skills/<name>/SKILL.md. Use name and description frontmatter; leave Claude-specific metadata and hooks out. Validate relative paths and exercise the skill on an authorized case using references/validation.md. Use existing checked-in utilities; avoid generated installers or implicit tool calls.

Follow project AGENTS.md and the current user scope. Keep external actions and release approvals separate.
