# PRD: Hokie House Swiper

## Problem Statement

Virginia Tech students looking for off-campus housing face dozens of Blacksburg complexes, each with several floor plans at different rents, commutes and amenities. Comparing them means juggling listing sites that quote rent differently, and choosing with roommates means endless group chats about who liked what. No single place lets a student narrow the field down to the handful of floor plans they would actually sign for, or shows which ones they and a roommate both want.

## Solution

Hokie House Swiper is a phone-first browser app. A Student swipes through a deck of Floor plans, one at a time: drag the card right to Like, left to Pass, or tap the buttons. Every Like goes onto the Student's Likes page, sorted cheapest first; Passes are kept there too, in their own view. A Student can filter the deck by Amenity (Pet-friendly, Furnished, Utilities included, In-unit laundry, Parking) and by Commute (Walk to campus, Bus route, Car needed). Roommate match shows the Floor plans two Students have both Liked, cheapest first: the plans worth touring together. Anyone using the app can maintain the Catalog of Complexes and Floor plans and manage Student profiles.

## User Stories

### Choosing who is swiping

1. As a Student, I want the app to open straight onto the deck with a profile picked for me the first time, so that I don't have to choose a profile before I can swipe.
2. As a Student, I want the app to remember my profile for the rest of my browser session, so that I don't pick it on every screen.
3. As a Student, I want to switch profiles in Settings, in the menu under my name, so that roommates sharing one phone or laptop can each swipe.
4. As a Student, I want the deck, Likes and Roommate match screens to ask me to add a profile only when none exist, so that I never swipe anonymously.

### Managing Student profiles

5. As a new Student, I want to create a profile with a display name, so that I can start swiping.
6. As a Student, I want a clear message when my display name is empty, longer than 50 characters, or already taken, so that I can fix it.
7. As a Student, I want my typed name kept in the form when it's rejected, so that I don't retype it.
8. As a Student, I want to see all profiles, rename mine, and delete mine after confirming, so that my profile stays accurate.
9. As a Student, I want my Swipes deleted along with my profile, so that nothing is left behind.

### Using the app on a phone

10. As a Student on my phone, I want the app laid out for a phone screen, with the main screens in a tab bar at the bottom within reach of my thumb, so that it feels like an app rather than a website.
11. As a Student on a laptop, I want the same screens to stay usable on a wide screen, so that I can also browse at a desk.
11a. As a Student, I want to choose a Light, Dark or System appearance in Settings, remembered on this device, so that the app is comfortable to use at night.

### Swiping the deck

12. As a Student, I want to see one Floor plan at a time with its name, Complex, Commute, beds, baths, rent per person, description and Amenities, so that I have what I need to decide.
13. As a Student on a phone, I want to drag the card right to Like and left to Pass, so that swiping feels natural.
14. As a Student, I want a short or slow drag to snap the card back without recording anything, so that I don't swipe by accident.
15. As a Student, I want the card to tilt and show "Like" or "Pass" as I drag, so that I know what will happen when I let go.
16. As a Student, I want Like and Pass buttons as well, so that I can swipe with a mouse, a keyboard, or with scripts turned off.
17. As a Student, I want the deck to show only Floor plans I haven't swiped yet, in random order, so that I never decide twice and see a mix of Complexes.
18. As a Student, I want to filter the deck by one or more Amenities, showing only Floor plans that have every one selected, so that a pet owner who needs parking sees only plans with both.
19. As a Student, I want to filter the deck by Commute, so that I only see places I can actually get to campus from.
19a. As a Student on a budget, I want to set a maximum rent per person, so that the deck only shows Floor plans I can afford.
19b. As a Student searching with a group, I want to filter the deck by number of bedrooms, so that I only see plans that fit my group.
19c. As a Student, I want to filter the deck by type of place (Apartment, Townhouse, House or Duplex), so that I can look only at, say, houses for my group.
20. As a Student, I want the Amenity, Commute, maximum rent and bedroom filters to combine and to stay in place after each Swipe, so that I set them once.
21. As a Student who has swiped every Floor plan, I want a "More places on the way" card, so that I know I am caught up and to check back as new places are listed. The deck never shows how many plans are left.
22. As a Student who is caught up, I want to reset my Passes after confirming, so that the plans I passed on come back while my Likes stay.
23. As a Student whose filters match nothing left, I want a message saying so rather than "More places on the way", so that I know to loosen the filters.

### Using Likes

24. As a Student, I want to see every Floor plan I've Liked in one list, cheapest first, so that I compare on price.
24a. As a Student, I want to see the Floor plans I've Passed on too, and move one to my Likes, so that a Pass isn't lost for good.
25. As a Student, I want each entry on my Likes to show its Complex, Commute, beds, baths and rent, so that I can compare without opening each one.
26. As a Student, I want to flip a Like to a Pass, or undo a Swipe to send the plan back to my deck, so that I can change my mind.
27. As a Student with no Likes, I want an empty-Likes message that points me to the deck, so that I know what to do next.

### Roommate match

28. As a Student, I want to choose another Student and see the Floor plans we have both Liked, cheapest first, so that we know which places to tour together.
29. As a Student, I want each matched plan to show its Complex, Commute, address, beds, baths and rent, so that we can plan the tour.
30. As a Student, I want a message when we have no plans in common, pointing us both to the deck, so that we know to keep swiping.
31. As a Student, I want to be stopped from matching with myself, so that the screen always compares two people.

### House hunt

31a. As a Student looking with friends, I want to start a House hunt, name it and choose who's in, so that we can look for one place together. A Student is in at most one House hunt.
31b. As a member, I want to set my own maximum rent that only I can see, so that the group respects my budget without my having to say the number.
31c. As a member, I want to swipe the deck for the group, so that I only see places with a bedroom for each of us and rent within the lowest budget, exact fits first.
31d. As a member, I want to see every place anyone in the group Liked, each labelled "Everyone Liked", "Waiting on …", "… passed" or "Split", ranked by how many of us Liked it, so that we can see what we agree on.
31e. As a member, I want a gentle note when one of us has passed on two or more places everyone else Liked, so that we talk it through instead of stalling.
31f. As a member, I want to add a roommate later or leave the group, so that the group can change; when the last member leaves, the House hunt ends.

### Map

31g. As a Student, I want to see how far each place is from campus on its deck card, so that I can weigh the walk before I swipe.
31h. As a Student, I want to tap a place on my Likes and see the fastest way from it to campus (drive and walk times with the routes, and a bus option), plus the nearest bus stops, so that I know what the daily trip would really be. The map is reached from places, not from its own tab.
31i. As anyone using the app, I want to give a Complex an optional location, so that it appears on the map; a Complex without one is listed as not on the map yet.

### Maintaining the Catalog: Complexes

32. As anyone using the app, I want to list every Complex with its Commute, address and number of Floor plans, so that I can see what the Catalog covers.
33. As anyone using the app, I want to view a Complex with its Floor plans, so that I see everything leased there.
34. As anyone using the app, I want to add and edit a Complex with a name, address, Commute and type, all required, with a clear message for each missing or invalid field, so that every Complex is complete.
35. As anyone using the app, I want deleting a Complex that still has Floor plans to be refused with a message, so that I can't wipe out plans and everyone's Swipes by accident.
36. As anyone using the app, I want to delete an empty Complex after confirming, so that closed communities can be removed.

### Maintaining the Catalog: Floor plans

37. As anyone using the app, I want to list every Floor plan with its Complex, Commute, beds, baths, rent and Amenities, so that I can browse without swiping.
38. As anyone using the app, I want to add a Floor plan with a name, Complex, beds, baths, rent per person, description and Amenities, so that new plans can be swiped on.
39. As anyone using the app, I want a clear error when the name or description is empty, so that every plan is identifiable and described.
40. As anyone using the app, I want a clear error when beds are not a whole number from 1 to 6, or baths are not 1 to 6 in half steps, so that layouts are believable.
41. As anyone using the app, I want a clear error when rent is missing, not a number, below $200, above $2,500, or given to more than two decimal places, so that rents are believable.
42. As anyone using the app, I want a clear error when the name already exists at the same Complex, while the same name at a different Complex is allowed, so that plans aren't duplicated.
43. As anyone using the app, I want every typed value kept when a plan is rejected, so that I only fix what was wrong.
44. As anyone using the app, I want to edit any field of a Floor plan with the same validation, including moving it to another Complex, so that the Catalog stays accurate.
45. As anyone using the app, I want to delete a Floor plan after confirming, removing every Swipe on it, so that deleted plans vanish from everyone's Likes and matches.

### First run and demo

46. As a grader cloning the repo, I want the app to start with about 19 real Blacksburg places across all three Commutes and all four types (apartments, townhouses, houses and duplexes), about 54 Floor plans, the 5 Amenities, and 3 Students whose Likes overlap, so that every screen, including Roommate match, has something to show.
47. As a grader, I want setup to be: load the schema, load the seed data, then run one command, so that I can run the app from a fresh clone.

## Implementation Decisions

### Modules

- **Database configuration.** Unchanged from the existing app: settings from environment variables with defaults for the course's Docker setup. The database is renamed to the Hokie House Swiper database.
- **Current Student.** Session-backed. When none is chosen, the first Student by name is picked automatically. The shell shows who is swiping; switching is in Settings (in the menu under the Student's name) and on the Students screen. Screens that need a Student ask for one only when no Students exist.
- **App shell.** Phone-first. Three main screens, Likes, Deck and Match, with Deck in the middle and emphasised as the main feature: a raised button in the phone's bottom tab bar, a filled pill in the laptop's top bar. The Catalog, Students and Settings are in a menu under the current Student's name, top right. The deck is one card in the middle of the screen, with no counts or side panels.
- **Settings.** In the menu under the Student's name. Two controls only: who is swiping, and appearance (Light, Dark or System, default System, which follows the device). The appearance is kept in a cookie for a year; an unknown value is refused with a message.
- **Students.** Unchanged screens and validation.
- **Complexes.** Replaces Locations: list, detail with its Floor plans, add, edit, refused delete while plans exist. Fields: name, address, Commute, type (Apartment, Townhouse, House or Duplex). Houses and duplexes are listed by street only, standing for the many single rentals there.
- **Floor plans.** Replaces Dishes: list, add, edit, delete, Amenities as checkboxes, the validation above.
- **Deck.** One random unswiped Floor plan for the current Student, honoring Amenity, Commute, maximum rent and bedroom filters carried in the URL. The maximum rent is a whole-dollar amount (a plan at exactly that rent is shown); the bedroom filter is an exact number from 1 to 6. Invalid filter values are ignored. Like and Pass are forms; a drag gesture script submits the same form when the card is released past a threshold, and snaps back otherwise.
- **Likes.** The current Student's Swipes in two views, Likes (default) and Passed, each cheapest first with its count. Liked plans can move to Passed, Passed plans to Liked, and either can be undone back into the deck. The old Shortlist address redirects here.
- **Roommate match.** Roommates are shown as cards with how many plans each has in common with the current Student and the cheapest of them. Choosing one shows "You & them" with the count and the shared plans, cheapest first, with addresses. With none chosen, it opens on the roommate with the most in common.
- **House hunt.** A second view under Match, beside One roommate. It shows the group, a "Swipe for the group" button, private budget, members (each shown as "Budget set" or "No budget yet", never the amount), and the ranked group list. The deck's "Fits [group]" filter requires beds of at least the group's size and rent at or under the lowest budget set.
- **Reset.** From the finished deck, deletes the current Student's Passes only.
- **Roommate match.** A Student picker (excluding the current Student) and the list of Floor plans both have Liked, cheapest first.

### Schema

| Table | Columns | Keys and rules |
|---|---|---|
| Complex | id, name, address, commute, home type, lat, lng | Commute is Walk to campus, Bus route or Car needed; all required except lat and lng, which are optional but go together |
| Floor plan | id, complex id, name, beds, baths, rent, description | Foreign key to Complex, **refusing delete**; name unique per Complex; beds 1–6; baths 1.0–6.0 in steps of 0.5; rent decimal 200.00–2500.00; description required |
| Amenity | id, name | Name unique; seeded only |
| Floor plan–Amenity | floor plan id, amenity id | Composite primary key; deleting a Floor plan removes its links |
| Student | id, display name | Unique, required, at most 50 characters |
| Swipe | student id, floor plan id, verdict, swiped at | Composite primary key; verdict Like or Pass; deleting a Student or Floor plan removes its Swipes |
| Bus stop | id, OpenStreetMap id, name, lat, lng | Seeded from OpenStreetMap; read only |
| House hunt | id, name | Name required, at most 50 characters |
| House hunt member | student id, house hunt id, max rent | Student id is the primary key (one House hunt each); max rent optional and private; deleting a Student or House hunt removes the membership |

Relationships: Complex → Floor plan is one-to-many. Floor plan ↔ Amenity and Student ↔ Floor plan (through Swipe) are many-to-many. Roommate match is a query joining two Students' Likes.

### Behavior

- Server-side validation on every create and edit, with flash messages and typed values kept; database constraints back up uniqueness and ranges.
- A Swipe on an already-swiped plan updates its verdict.
- Every delete and the reset ask for confirmation.
- Rent shows as dollars per person per month, for example "$650 / person".
- The drag gesture works with touch and mouse, respects reduced-motion settings, and never replaces the buttons.

### Data

- Real Blacksburg student Complexes and addresses; Floor plans with approximate per-person rents; the seed file and README label rents and Amenities as demo data to confirm with each Complex.

## Testing Decisions

- **What makes a good test:** each test drives the app through an HTTP request with Flask's test client and checks the response and the database, never internal helpers or SQL text.
- **The seam:** the test client against a real MySQL test database, rebuilt from the schema and seed files before each test. No mocks.
- **The drag gesture:** it submits the same form as the buttons, so HTTP tests cover the outcome of a swipe. The gesture itself is checked in a real browser (headless and on a phone), not with a JavaScript test framework.
- **What's tested:** Student validation; Complex validation and refused delete; Floor plan validation (each beds, baths, rent and text rule, duplicate names); deck filters (every selected Amenity, Commute, type, maximum rent including a plan at exactly the maximum, bedrooms, all combined, kept across Swipes, invalid values ignored, the two empty messages); Swipe updates; reset of Passes only; Shortlist order and actions; Roommate match (common Likes only, cheapest first, none in common, not with yourself, no Student chosen); cascades; the automatic choice of Student and the prompt when no Students exist; the appearance choice (default System, remembered on every screen, unknown values refused).
- **Prior art:** the existing pytest suite and its fixtures, adapted to the new schema.

## Out of Scope

- Passwords, login, admin roles.
- Live availability, lease dates, applications, deposits or payments.
- Scraping or fetching listings from complex websites or listing services.
- Maps, directions or commute times; Commute is a fixed label.
- Photos or file uploads.
- Messaging between Students; Roommate match only shows common Likes.
- Recommendations beyond Shortlist and match ordering.
- Native iOS or Android apps, offline mode, push notifications.
- Deployment.

## Further Notes

- **Decisions made while writing this PRD, not settled in the grill.** Review these first:
  - The tab bar holds Likes, Deck and Match, with Deck in the middle; everything else is in the menu under the Student's name.
  - A Complex's name is not required to be unique.
  - The drag threshold: the card must travel about a third of its width to count as a Swipe.
  - Roommate match is a separate screen rather than part of Likes.
- The pivot from food to housing is recorded in part 2 of `docs/grill-transcript.md`; the food-version PRD and issues are archived in `docs/archive/` and `issues/archive-food/`.
- Domain vocabulary: `CONTEXT.md`.
