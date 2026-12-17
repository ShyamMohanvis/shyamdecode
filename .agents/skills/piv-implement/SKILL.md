---
name: piv-implement
description: Executes an implementation plan task-by-task with validation after each step. Use when executing a structured engineering plan in Reel Studio.
license: MIT
attribution: "Adapted from Cole Medin (https://github.com/coleam00/skills), Copyright (c) 2026 Cole Medin. Tailored for Antigravity & Reel Studio."
compatibility: Antigravity agent, Windows / cross-platform PowerShell / Python, Node.js 20+
---

# Execute: Implement from Plan (Reel Studio)

## Objective

Execute an approved implementation plan task-by-task, running validation after each modification to prevent regression accumulation.

## Execution Procedure

### 1. Read the Entire Plan
- Verify all tasks, target files, and dependencies before beginning.
- Ensure all required environment variables and tools are in place.

### 2. Execute Tasks Atomically
For EACH task in the plan:
1. **Navigate & Inspect**: Read the exact target file and surrounding context.
2. **Apply Changes**: Edit or write code adhering strictly to existing conventions.
3. **Verify Locally**:
   - Run the task's specific verification command immediately.
   - Do NOT proceed to the next task if the verification fails.
   - Fix errors before moving forward.

### 3. Run Validation Suite
After all atomic tasks are complete:
- Execute the Reel Studio validation suite (`python reel/scripts/piv_validate.py`).
- Check TypeScript type safety (`npx tsc -p reel/tsconfig.json`).
- Check distribution unit tests (`python -m unittest discover -s reel/distribution/tests -t reel`).
- Check code-only rendering integrity (`node reel/scripts/verify_code_only_renderer.mjs`).

### 4. Implementation Report
Write an implementation summary covering:
- **Tasks Completed**: List of modified/created files.
- **Tests Added/Updated**: Test cases and execution outputs.
- **Validation Verdict**: Results of the validation suite.
- **Deviations**: Any intentional divergence from the plan and rationale.
