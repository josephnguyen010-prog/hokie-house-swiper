# 01 - Foundation: schema, seed data, app shell and test harness

Status: done
Type: AFK
PRD stories: 50, 51

## What to build

Replace the template's Northwind demo with the Hokie Food Swiper skeleton. The database schema (Location, Dish, Tag, Dish–Tag, Student, Swipe, with every key and constraint from the PRD) and the seed data (about 8 Locations across both Areas, about 40 Dishes, the 4 Tags, 3 Students with Swipes) can be loaded from the two SQL files. The app reads its database settings from environment variables, with defaults that keep the course's Docker setup working. The home page shows the app name and live counts of Locations, Dishes and Students, and the navigation bar links to the Hokie Food Swiper pages. A pytest harness rebuilds a separate test database from the schema and seed files before each test, and drives the app through Flask's test client.

## Acceptance criteria

- [x] Loading the schema file and then the seed file into an empty MySQL server succeeds.
- [x] The schema declares primary keys, foreign keys, unique constraints, a refusing foreign key from Dish to Location, and cascades from Student and Dish to Swipe and from Dish to Dish–Tag.
- [x] The seed data has Locations in both Areas, about 40 Dishes, 4 Tags, and 3 Students with a mix of Like and Pass Swipes.
- [x] Database host, port, user, password and name come from environment variables, with defaults.
- [x] The home page shows the app name and the counts from the database.
- [x] The Northwind demo pages and routes are gone.
- [x] A test loads the home page against the test database and checks the counts.

## Blocked by

None - can start immediately
