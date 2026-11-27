# AI usage disclosure

## Status
This is an ongoing record, initialized November 27, 2026. Development has begun with the game model and validation. Update it after each development phase with actual assistance, verification, corrections, and student review.

## Tools and contributions so far
- **ChatGPT, planning conversation:** Helped develop the GameVault idea, finalize ten features, choose Python 3.12 with JSON/argparse/Rich/pytest/uv, outline modules and development phases, and provide setup guidance. The user reports completing the repository and environment setup themselves.
- **Codex, initial documentation review:** Retrieved the planning conversation and course assignment, inspected the existing repository and scaffold, checked installed Python/Rich/pytest versions, and drafted AGENTS.md, this disclosure, and the preliminary README. No application implementation, tests, commits, or pushes were requested in this phase.

## Verification and corrections
During setup, Codex confirmed the project virtual environment uses Python 3.12.14 with Rich 15.0.0 and pytest 9.2.0. At that point the repository contained only the generated greeting, with no test suite or CI workflow. Dependency declarations include Rich and pytest, and the Git remote points to the GameVault repository; public visibility was not verified.

The planning guidance used `A:\gamevault` as an example path. Inspection located the actual repository at `A:\Codex\GameVault`. Inspection also found that the suggested additional ignore rules were not in the current `.gitignore`. This was reported rather than assumed complete. The README therefore distinguishes planned features from working functionality.

An initial uv lock check encountered a local cache permission error. Retrying with normal local cache access succeeded: `uv lock --check --offline` resolved 10 packages. This verified the lockfile without updating dependencies. The earlier error was environmental, not an application defect.

## Phase 2, section 1: game model and validation
At the user's request, Codex implemented a simple Game dataclass with defaults, trimmed text, and validation for IDs, status, playtime, ratings, dates, and notes. It added pytest coverage and missing ignore rules for local library data, temporary saves, environment files, and test output. The user requested simple code without unnecessary inline notes.

Verification: `uv run --locked pytest` passed all 41 test cases on Python 3.12.14. Cases cover valid inputs, boundaries, invalid values, and an invalid dataclass replacement preserving the original game. The restricted uv cache again caused a permission error; retrying with normal cache access succeeded. JSON storage and the interfaces are not implemented in this section. Codex has not committed or pushed these changes.

## Phase 2, section 2: JSON storage
The user reported committing and pushing the model section and authorized the next step. Codex added LibraryData, JSON loading/saving, validation of stored fields and library consistency, and storage tests using pytest temporary directories. Saves validate mutable games again, preserve next_id, refuse to overwrite invalid existing files, and use temporary-file replacement. Tests cover round trips, corrupted data, duplicates, missing files, and filesystem failures. No dependencies were added, and the CLI remains the scaffold.

Verification: `uv run --locked pytest` passed all 66 cases (41 model cases and 25 storage cases). Review identified that write encoding failures and temporary-file cleanup errors also needed clear StorageError messages; these were handled before final verification. No commit or push was performed by Codex.

## Review and lessons still to complete
The storage section is awaiting student review. Before submission, add concrete examples of AI suggestions accepted or changed, mistakes found through tests or manual review, and the student's own reflection on what to do differently. Do not invent mistakes or reflections to fill this section.
