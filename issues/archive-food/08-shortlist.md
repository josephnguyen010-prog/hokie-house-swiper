# 08 - The Shortlist

Status: done
Type: AFK
PRD stories: 27, 28, 29, 30, 31, 32, 33

## What to build

The Shortlist page shows the current Student's liked Dishes grouped by Location. Each group shows the Location's Area and how many Dishes the Student liked there. Groups are ordered by that count, most first, with ties broken by Location name; Dishes inside a group are ordered by name. Each Dish can be flipped to Pass or have its Swipe removed (sending it back to the deck). With no Likes, the page points the Student to the deck.

## Acceptance criteria

- [x] Only the current Student's Likes appear, never Passes or other Students' Likes.
- [x] Dishes are grouped by Location, with the Area and like count shown.
- [x] Groups are ordered by like count, then Location name.
- [x] Flipping a Dish to Pass removes it from the Shortlist.
- [x] Removing a Swipe removes it from the Shortlist and returns the Dish to the deck.
- [x] With no Likes, an empty-Shortlist message links to the deck.
- [x] Without a current Student, the page asks for one.

## Blocked by

- #06
