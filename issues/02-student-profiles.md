# 02 - Student profiles

Status: done
Type: AFK
PRD stories: 5, 6, 7, 8, 9, 10, 11, 12, 13

## What to build

A Students page that lists every Student, with pages to create and rename a Student and a confirmed delete. A display name is required, at most 50 characters, and unique; each violation is rejected with a clear message and the typed name kept in the form. Deleting a Student removes their Swipes.

## Acceptance criteria

- [x] The Students page lists every Student.
- [x] Creating a Student with a valid display name saves it.
- [x] An empty, over-50-character or duplicate display name is rejected with a message, nothing is saved, and the typed name stays in the form.
- [x] Renaming applies the same validation (renaming to your own current name is allowed).
- [x] Deleting asks for confirmation, and removes the Student and their Swipes.

## Blocked by

- #01
