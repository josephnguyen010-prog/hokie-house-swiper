# 12 - Reset clears Passes only and keeps Likes

Status: done
Type: AFK
PRD stories: 25

## What to build

The finished deck's reset now deletes only the current Student's Passes. Their Likes stay, so their Shortlist survives, and the Dishes they passed on come back into the deck. If they have no Passes to reset, the app says so.

## Acceptance criteria

- [x] The reset button and its confirmation say Passes, not all Swipes.
- [x] Reset deletes the current Student's Passes and none of their Likes.
- [x] Other Students' Swipes are untouched.
- [x] Passed Dishes reappear in the deck after reset; liked Dishes do not.
- [x] Resetting with no Passes shows a "no Passes to reset" message.

## Blocked by

- #09
