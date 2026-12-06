# 03 - Floor plans

Status: open
Type: AFK
PRD stories: 37, 38, 39, 40, 41, 42, 43, 44, 45

## What to build

A Floor plans screen listing every plan with its Complex, Commute, beds, baths, rent and Amenities; add and edit with name, Complex, beds, baths, rent, description and Amenity checkboxes; a confirmed delete that removes the plan's Swipes.

## Acceptance criteria

- [ ] Empty name or description is rejected with a message.
- [ ] Beds must be a whole number 1–6; baths 1–6 in half steps; each failure has its own message.
- [ ] Rent must be present, numeric, $200–$2,500 and at most two decimals.
- [ ] A duplicate name at the same Complex is rejected; at a different Complex it is allowed.
- [ ] Rejected forms keep every typed value; editing can move a plan and change its Amenities.
- [ ] Deleting a plan removes its Amenity links and Swipes.

## Blocked by

- #02
