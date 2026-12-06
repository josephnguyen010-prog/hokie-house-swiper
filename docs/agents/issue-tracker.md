# Issue tracker: local markdown

Issues live as markdown files in `issues/` at the repo root. There is no remote tracker.

## Files
- One issue per file, named `NN-short-slug.md` with a two-digit number in publish order,
  e.g. `issues/01-schema-and-seed.md`.
- The number is the issue's identifier. Refer to it as `#01` in other issues and in commit messages.

## Issue format
- First line: `# NN - <title>`
- Then a metadata block:
  - `Status:` open | in-progress | done
  - `Type:` AFK | HITL
  - `PRD stories:` the user story numbers from `docs/prd.md` it covers
- Then the sections from the to-issues template: What to build, Acceptance criteria, Blocked by.

## Workflow
- Creating an issue: write the file and commit it. Raw AI-generated issues are committed
  before anyone edits them.
- Working an issue: set `Status: in-progress`. When its acceptance criteria are checked off,
  set `Status: done` in the same commit that completes it.
- Commits that implement an issue reference it, e.g. "Implement Dish CRUD (#03)".
- Issues are never deleted. An issue dropped from scope keeps its file, with `Status: done`
  and a line saying why it was dropped.
