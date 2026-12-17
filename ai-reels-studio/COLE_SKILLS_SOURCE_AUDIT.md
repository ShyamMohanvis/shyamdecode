# Cole skills source, installation and security audit

Audited upstream commit `bca556037b7f95b3f3ea7e0653e5c490146dbfb8` from the default branch, dated November 14, 2026. The README documents editable project-local installation using the skills CLI. The root LICENSE grants the MIT permission to use, adapt and redistribute with the copyright and permission notice. Each installed directory contains that notice, copyright 2026 Cole Medin. The local runtime retains its existing Python/Pillow/FFmpeg dependencies. [Pinned source](https://github.com/coleam00/skills/tree/bca556037b7f95b3f3ea7e0653e5c490146dbfb8) · [License](https://github.com/coleam00/skills/blob/bca556037b7f95b3f3ea7e0653e5c490146dbfb8/LICENSE)

## Inventory and installation

1. Inspected a clean shallow HTTPS checkout, the eight complete definitions, their local resource tree and Git file modes. The selection contains thirteen regular Markdown files (eight spines, four references and one template), zero executable payloads and zero symlinks. Examples of future scripts inside the authoring documentation are prose. No third-party hooks were run.
2. Ran `npx skills add coleam00/skills --list`. The CLI enumerated 39 skills. Installed from the local checkout at the verified SHA to avoid a moving remote branch between audit and installation. The equivalent command from the project root, given the checkout in $checkout, is:

   ~~~powershell
   npx.cmd skills add $checkout --agent codex --copy --yes --skill prime-codebase piv-plan-implementation piv-implement piv-validate piv-review-changes piv-investigate-issue rules-check-drift skills-create
   ~~~

3. The CLI reported eight copied skills at `.agents/skills/<name>` for Codex. Compared all thirteen files byte-for-byte with the checkout before adaptation. Added MIT notices and replaced the eight active spines with local Codex versions. All five companion documents remain byte-identical. No git init, browser automation, GitHub mutation, branch, plugin, global skill install, runtime package install or hook configuration was part of this installation. The npm launcher can use a user cache; npm lifecycle scripts were disabled for these invocations.
4. The [installed inventory](review/COLE_SKILLS_INVENTORY.json) records Git-blob hashes, Windows checkout hashes, path-by-path installed SHA-256 and license hashes. The CLI's `skills-lock.json` records its actual local staging source and its pre-adaptation hashes. For reproduction use the recorded SHA and inventory; the temporary checkout path in the CLI lock is machine-specific. Blind CLI updates could discard the Codex adaptations.

## Execution surface and adaptations

| Skill | Upstream inputs, commands, dependencies and writes | Project-local behavior |
|---|---|---|
| prime-codebase | Read-only Git listing, log and status; Unix tree; optional Jira/Confluence MCP calls. Claude inline shell expansion. | Read current project files, episode manifests and SHA-256 evidence. Use rg on Windows. No implicit inline shell. |
| piv-plan-implementation | Optional tracker/epic lookup, research, parallel agents and interview. Writes .claude/plans. Template contains placeholder commands. | Capture observed defect, owning file, scope, preservation checks and real command in the episode repair log. Resolve only material open questions. |
| piv-implement | Reads a plan, runs its commands and can create a feature branch or stop for a stash/commit. Writes .claude/reports and suggests PR/commit skills. | Implement and test each scoped edit, with versioned private exports. No automatic Git operations. |
| piv-validate | Blank stack-dependent test/type/lint templates; optional server startup and negative control. | Run the local unittest suite and scripts/validate_cole_review.py. The EP002 report cannot confer publication/creative approval. |
| piv-review-changes | git status/diff/ls-files, reads changed sources and writes .claude/code-reviews. | Use change inventory and actual media evidence when outside Git. Findings cite source and verified test. |
| piv-investigate-issue | Requires GitHub origin, authenticated gh, issue reads, parallel Claude Task agents, git log/blame; writes docs/issues and posts gh issue comment. | Local reproduction and source-based RCA. External issue posting omitted. The checkout of the reference repository does not make the production folder a Git repository. |
| rules-check-drift | Reads Git ranges, CLAUDE.md/AGENTS.md. Advisory output and potential follow-on edits. | Read AGENTS.md and changed implementation. Use local scope and check durable invariants only. |
| skills-create | Writes a skill directory under .claude/skills. Invokes four Markdown references and one template, mentions optional scripts, hooks, Claude permissions and delegated review. | Adapt discovery path to .agents/skills. Use concise name/description, optional references and existing tools. No hooks, permission frontmatter or automatic execution from examples. |

Upstream has no binary dependency for reading these skill files. Git and optional tracker CLIs/MCP, tool-enabled agents and a shell are behavioral dependencies of particular instructions. Node/npm were used for the installer only. The significant risks here come from executing the prose with agent privileges: branch changes, external disclosure via posting an RCA, starting arbitrary plan-defined commands and treating a generic validation template as a test result. The installed adapters remove those automatic paths. The parent project's AGENTS.md and the current user's scope govern each invocation. Combining a technical result with listening, artistic or publishing approval is outside this integration.

## Verification

Installation discovered all eight names, copied their complete selected trees, and verified each before adaptation. Rehash installed files with the inventory to detect further edits. Skill discovery is project-local; the current run can access the files explicitly and the CLI confirms the Codex destination. Automatic activation in a freshly restarted desktop chat was not tested. The episode proof and its validation report separately establish what this installation accomplished on actual media.
