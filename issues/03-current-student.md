# 03 - Choosing the current Student

Status: open
Type: AFK
PRD stories: 1, 2, 3, 4

## What to build

A dropdown in the navigation bar on every page lists the Students. Choosing one makes them the current Student for the rest of the browser session; choosing another switches. Pages that need a current Student (the deck and the Shortlist) ask the visitor to choose one when none is set. If the current Student is deleted, the session forgets them.

## Acceptance criteria

- [ ] Every page shows the Student dropdown, with the current Student selected.
- [ ] Choosing a Student stores them in the session and returns to the page the visitor was on.
- [ ] A page that requires a current Student shows a "choose a Student" prompt when none is set.
- [ ] Deleting the current Student clears them from the session.

## Blocked by

- #02
