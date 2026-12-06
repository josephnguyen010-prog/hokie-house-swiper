# 01 - Housing foundation: schema, seed data and rename

Status: open
Type: AFK
PRD stories: 1, 2, 3, 4, 5, 6, 7, 8, 9, 22, 46

## What to build

Replace the food schema with the housing one (Complex, Floor plan, Amenity, Floor plan–Amenity, Student, Swipe) and seed it with about 8 real Blacksburg student Complexes across the three Commutes, about 30 Floor plans at approximate per-person rents, the 5 Amenities, and 3 Students whose Likes overlap. Rename the app to Hokie House Swiper and its database. Profiles, the current Student and the reset of Passes keep working, with their tests adapted to the new data.

## Acceptance criteria

- [ ] The schema declares every key, range and cascade in the PRD, including a refusing foreign key from Floor plan to Complex.
- [ ] The seed loads 8 Complexes (every Commute used), about 30 Floor plans each with a description, 5 Amenities, and 3 Students with overlapping Likes.
- [ ] Rents and Amenities are labelled as demo data in the seed file and README.
- [ ] The app's name is Hokie House Swiper everywhere.
- [ ] Student, current-Student and reset tests pass against the new data.

## Blocked by

None - can start immediately
