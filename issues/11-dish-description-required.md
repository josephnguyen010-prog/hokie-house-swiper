# 11 - Dish descriptions are required

Status: open
Type: AFK
PRD stories: 42a, 43

## What to build

A Dish can no longer be saved without a description, so Students with allergies can check what's in it. Adding or editing a Dish with an empty description is rejected with a clear message, keeping every typed value. The database enforces it too.

## Acceptance criteria

- [ ] Adding a Dish with an empty or blank description shows a message and saves nothing.
- [ ] Editing a Dish to an empty description is rejected the same way.
- [ ] The schema declares the description as required.
- [ ] Every seeded Dish has a description.

## Blocked by

- #05
