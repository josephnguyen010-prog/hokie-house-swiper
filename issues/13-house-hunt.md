# 13 - House hunt: look for a place as a group

Status: done
Type: AFK
PRD stories: 31a, 31b, 31c, 31d, 31e, 31f

## What to build

Let a group of Students look for one place together. A House hunt has a name and members; each member keeps a private maximum rent. The deck gets a "Fits [group]" filter: a bedroom for everyone and rent within the lowest budget, exact fits first. A House hunt view under Match lists every place anyone in the group Liked, labelled by where the group stands and ranked by agreement, with a gentle note when one member keeps passing on places everyone else Liked.

## Acceptance criteria

- [x] A Student can start a House hunt with a name and roommates who aren't in another one, add someone later, and leave; the last one out ends it.
- [x] Each member can set or clear their budget; nobody else ever sees the amount.
- [x] With "Fits [group]" on, every card has beds of at least the group's size and rent within the lowest budget, and swiping keeps the filter on.
- [x] The group list labels each place Everyone Liked, Waiting on…, …passed or Split, most Likes first, then fewest Passes, then cheapest.
- [x] A member who passed on two or more places everyone else Liked gets a "Worth a chat" note.
- [x] Existing databases upgrade with `db/upgrade-house-hunts.sql`, keeping Students and Swipes.
- [x] Checked in a browser at phone and laptop width.

## Blocked by

- #12
