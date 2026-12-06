# 01 - Housing foundation: schema, seed data and rename

Status: done
Type: AFK
PRD stories: 1, 2, 3, 4, 5, 6, 7, 8, 9, 22, 46

## What to build

Replace the food schema with the housing one (Complex, Floor plan, Amenity, Floor plan–Amenity, Student, Swipe) and seed it with about 8 real Blacksburg student Complexes across the three Commutes, about 30 Floor plans at approximate per-person rents, the 5 Amenities, and 3 Students whose Likes overlap. Rename the app to Hokie House Swiper and its database. Profiles, the current Student and the reset of Passes keep working, with their tests adapted to the new data.

## Acceptance criteria

- [x] The schema declares every key, range and cascade in the PRD, including a refusing foreign key from Floor plan to Complex.
- [x] The seed loads 8 Complexes (every Commute used), about 30 Floor plans each with a description, 5 Amenities, and 3 Students with overlapping Likes.
- [x] Rents and Amenities are labelled as demo data in the seed file and README.
- [x] The app's name is Hokie House Swiper everywhere.
- [x] Student and current-Student tests pass against the new data.
- [ ] Reset tests: moved to #04, since reset needs the deck.

## Blocked by

None - can start immediately
