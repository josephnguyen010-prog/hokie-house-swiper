# 05 - Maximum rent and bedroom filters

Status: open
Type: AFK
PRD stories: 19a, 19b, 20

## What to build

The deck's filter form gains a maximum rent (whole dollars; a plan at exactly the maximum is shown) and an exact bedroom count from 1 to 6. Both combine with the Amenity and Commute filters and survive each Swipe. Invalid values are ignored.

## Acceptance criteria

- [ ] With a maximum rent, only plans at or under it appear, including one at exactly the maximum.
- [ ] With a bedroom count, only plans with exactly that many beds appear.
- [ ] All four filters combine and stay in place after a Swipe.
- [ ] Invalid maximum rent or bedroom values are ignored rather than erroring.

## Blocked by

- #04
