# AI usage disclosure

## Status
This is an ongoing record, initialized November 27, 2026. Application development has not begun. Update it after each development phase with actual assistance, verification, corrections, and student review.

## Tools and contributions so far
- **ChatGPT, planning conversation:** Helped develop the GameVault idea, finalize ten features, choose Python 3.12 with JSON/argparse/Rich/pytest/uv, outline modules and development phases, and provide setup guidance. The user reports completing the repository and environment setup themselves.
- **Codex, initial documentation review:** Retrieved the planning conversation and course assignment, inspected the existing repository and scaffold, checked installed Python/Rich/pytest versions, and drafted AGENTS.md, this disclosure, and the preliminary README. No application implementation, tests, commits, or pushes were requested in this phase.

## Verification and corrections
Codex confirmed the project virtual environment uses Python 3.12.14 with Rich 15.0.0 and pytest 9.2.0. The repository contains only the generated greeting and no test suite or CI workflow yet. Dependency declarations include Rich and pytest, and the Git remote points to the GameVault repository; public visibility was not verified.

The planning guidance used `A:\gamevault` as an example path. Inspection located the actual repository at `A:\Codex\GameVault`. Inspection also found that the suggested additional ignore rules were not in the current `.gitignore`. This was reported rather than assumed complete. The README therefore distinguishes planned features from working functionality.

An initial uv lock check encountered a local cache permission error. Retrying with normal local cache access succeeded: `uv lock --check --offline` resolved 10 packages. This verified the lockfile without updating dependencies. The earlier error was environmental, not an application defect.

## Review and lessons still to complete
No AI-generated application code has been reviewed or tested because none has been implemented. The student has not yet approved these documentation drafts. Before submission, add concrete examples of AI suggestions accepted or changed, mistakes found through tests or manual review, and the student's own reflection on what to do differently. Do not invent mistakes or reflections to fill this section.
