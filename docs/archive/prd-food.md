# PRD: Hokie Food Swiper

## Problem Statement

Virginia Tech students have too many options for what to eat. Between the dining locations on campus and the restaurants downtown in Blacksburg, there are dozens of places and hundreds of dishes, and choosing a meal turns into scrolling, second-guessing and settling for the usual. No single place lets a student narrow everything down to the handful of dishes they actually want, or tells them which Location to walk to for the most of them.

## Solution

Hokie Food Swiper is a browser app where a Student swipes through a deck of Dishes from both campus and downtown, one Dish at a time, pressing **Like** or **Pass**. Every Like goes onto the Student's Shortlist. The Shortlist groups liked Dishes by Location and puts the Location with the most Likes first, so "what should I eat?" becomes "go to this Location and choose from these few Dishes."

Students can filter the deck by dietary Tag (Vegetarian, Vegan, Gluten-free, Halal) and by Area (On campus or Downtown). They can change their mind about any Swipe later. Anyone using the app can maintain the Catalog of Locations and Dishes, and can manage Student profiles.

## User Stories

### Choosing who is swiping

1. As a Student, I want to pick my profile from a dropdown in the navigation bar, so that my Swipes and Shortlist are mine and not someone else's.
2. As a Student, I want the app to remember which profile I picked for the rest of my browser session, so that I don't have to pick it again on every page.
3. As a Student, I want to switch to a different profile from the same dropdown, so that friends sharing one laptop can each use the app.
4. As a Student, I want the deck and Shortlist pages to ask me to choose a profile if I haven't picked one, so that I'm never swiping anonymously by accident.

### Managing Student profiles

5. As a new Student, I want to create a profile by entering a display name, so that I can start swiping.
6. As a Student, I want to be told clearly when my display name is empty, so that I know a name is required.
7. As a Student, I want to be told clearly when my display name is longer than 50 characters, so that I can shorten it.
8. As a Student, I want to be told clearly when my display name is already taken, so that two people don't end up sharing the name "Alex."
9. As a Student, I want my typed display name kept in the form when it's rejected, so that I don't have to retype it.
10. As a Student, I want to see a list of all Student profiles, so that I can find mine.
11. As a Student, I want to rename my profile, with the same validation as creating it, so that I can fix a typo.
12. As a Student, I want to delete my profile after confirming, so that my data is gone when I stop using the app.
13. As a Student, I want my Swipes deleted along with my profile, so that no orphaned data is left behind.

### Swiping the deck

14. As a Student, I want to see one Dish at a time with its name, Location, Area, price, description and Tags, so that I have enough information to decide.
15. As a Student, I want a **Like** button that adds the Dish to my Shortlist and shows me the next Dish, so that I can build my Shortlist quickly.
16. As a Student, I want a **Pass** button that records that I don't want the Dish and shows me the next one, so that it doesn't appear again.
17. As a Student, I want the deck to show only Dishes I haven't swiped yet, so that I never decide on the same Dish twice.
18. As a Student, I want the deck to come in random order, so that I don't have to swipe through every Dish at one Location before I see another.
19. As a Student, I want to filter the deck by one or more Tags, so that I only see Dishes that fit my diet.
20. As a gluten-free vegetarian Student, I want selecting several Tags to show only Dishes carrying every selected Tag, so that I'm never shown something that fits only part of my diet.
21. As a Student, I want to filter the deck by Area (On campus or Downtown), so that I only see Dishes I'm willing to walk to tonight.
22. As a Student, I want to combine Tag and Area filters, so that I can ask for "vegan and on campus."
23. As a Student, I want my filters to stay in place after each Like or Pass, so that I don't have to set them again for every Dish.
24. As a Student who has swiped every Dish, I want a "you've seen everything" message, so that I know the deck is finished and not broken.
25. As a Student who has seen everything, I want a button to reset my Passes, after confirming, so that the Dishes I passed on come back into my deck while my Likes stay on my Shortlist.
26. As a Student whose filters match no unswiped Dishes, I want a message saying so, rather than "you've seen everything," so that I know to loosen my filters.

### Using the Shortlist

27. As a Student, I want to see all the Dishes I've Liked, so that I can choose what to eat from a short list.
28. As a Student, I want my Shortlist grouped by Location, so that I can see what I'd get at each place.
29. As a Student, I want the Location with the most liked Dishes listed first, so that the app effectively tells me where to go.
30. As a Student, I want each Location group to show its Area and how many Dishes I liked there, so that I can weigh distance against choice.
31. As a Student, I want to flip a Like to a Pass from my Shortlist, so that I can drop a Dish I've gone off.
32. As a Student, I want to remove a Swipe entirely from my Shortlist, so that the Dish goes back into my deck to decide on again.
33. As a Student with no Likes yet, I want an empty-Shortlist message that points me to the deck, so that I know what to do next.
33a. As a Student who still can't choose, I want a "Decide for me" button that picks one Dish at random from my Shortlist and tells me where to get it, so that I don't have to make the final call.
33b. As a Student who doesn't like the pick, I want to ask for another pick, so that I'm not stuck with the first one.

### Maintaining the Catalog: Locations

34. As anyone using the app, I want to list all Locations with their Area and number of Dishes, so that I can see what the Catalog covers.
35. As anyone using the app, I want to add a Location with a name and an Area, so that a new restaurant or dining location can be included.
36. As anyone using the app, I want a clear error when a Location name is empty or its Area is missing, so that I fix it before saving.
37. As anyone using the app, I want to edit a Location's name and Area, so that I can correct mistakes.
38. As anyone using the app, I want to view a Location's page listing its Dishes, so that I can see everything sold there.
39. As anyone using the app, I want deleting a Location that still has Dishes to be refused with a message telling me to remove its Dishes first, so that I can't wipe out Dishes and everyone's Swipes by accident.
40. As anyone using the app, I want to delete a Location that has no Dishes after confirming, so that closed places can be removed.

### Maintaining the Catalog: Dishes

41. As anyone using the app, I want to list all Dishes with their Location, Area, price and Tags, so that I can browse the Catalog without swiping.
42. As anyone using the app, I want to add a Dish with a name, Location, price, description and Tags, so that new menu items can be swiped on.
42a. As a Student with food allergies, I want every Dish to have a description, so that I can check what's in it before I Like it.
43. As anyone using the app, I want a clear error when a Dish name or description is empty, so that every Dish is identifiable and describes what's in it.
44. As anyone using the app, I want a clear error when a price is missing, not a number, negative, over $100.00 or given to more than two decimal places, so that prices are believable.
45. As anyone using the app, I want a clear error when a Dish name already exists at the same Location, so that a Location's Dishes aren't duplicated.
46. As anyone using the app, I want to be allowed to add a Dish with the same name as one at a different Location, so that the cheeseburger at two places can be two Dishes.
47. As anyone using the app, I want all my typed values kept in the form when a Dish is rejected, so that I only fix the field that was wrong.
48. As anyone using the app, I want to edit any field of a Dish, including moving it to another Location, with the same validation, so that the Catalog stays accurate.
49. As anyone using the app, I want to delete a Dish after confirming, and have every Student's Swipes on it removed, so that deleted Dishes disappear from every Shortlist.

### First run and demo

50. As a grader cloning the repo, I want the app to start with about 8 Locations, about 40 Dishes, 4 Tags and 3 Students who already have Swipes, so that every page has real-looking data straight away.
51. As a grader, I want setup to be: load the schema, load the seed data, then run one command, so that I can run the app from a fresh clone.

## Implementation Decisions

### Modules

- **Database configuration.** The template opens one MySQL connection at import time, with the host, port, password and database name hard-coded. Each of these settings will instead be read from an environment variable, with the current values as defaults (except the database name, which becomes the Hokie Food Swiper database). Tests point the app at a separate test database through the same variables.
- **Current Student.** A small piece of shared logic that reads the current Student from the session, supplies the list of Students to the navigation-bar dropdown on every page, and handles switching. If the Student in the session no longer exists (for example, the profile was deleted), the session is cleared and the Student is asked to choose again.
- **Students.** Pages and routes for list, create, edit and delete, with validation of the display name.
- **Locations.** Pages and routes for list, detail (with its Dishes), create, edit and delete. Deleting is refused while the Location has Dishes.
- **Dishes.** Pages and routes for list, create, edit and delete. The create and edit form sets the Dish's Tags with a group of checkboxes. A description is required.
- **Deck.** One page that shows a single random unswiped Dish for the current Student, honoring the Tag and Area filters, with Like and Pass buttons. A Swipe is a form submission followed by a redirect back to the deck with the same filters.
- **Shortlist.** One page with the current Student's Likes, grouped and ordered by Location, plus actions to flip a Swipe to Pass or remove it, and a "Decide for me" action that picks one liked Dish at random.
- **Reset.** From the finished deck, a reset action deletes the current Student's Passes only. Their Likes, and so their Shortlist, are kept.
- **Template clean-up.** The template's Northwind demo pages (suppliers, products, search, charts) are removed, and the navigation bar is replaced with Hokie Food Swiper's pages.

### Schema

| Table | Columns | Keys and rules |
|---|---|---|
| Location | id, name, area | `area` is either On campus or Downtown; name required |
| Dish | id, location id, name, price, description (required) | Foreign key to Location, **refusing delete** while Dishes exist; name unique per Location; price is a decimal with two places, 0.00–100.00 |
| Tag | id, name | Name unique; seeded only, no screens to edit |
| Dish–Tag | dish id, tag id | Composite primary key; foreign keys to Dish and Tag; deleting a Dish removes its Tag links |
| Student | id, display name | Display name unique, required, at most 50 characters |
| Swipe | student id, dish id, verdict, swiped at | Composite primary key (one Swipe per Student per Dish); verdict is Like or Pass; deleting a Student or a Dish removes its Swipes |

Relationships: Location → Dish is one-to-many. Dish ↔ Tag and Student ↔ Dish (through Swipe) are many-to-many.

### Behavior

- Validation runs on the server for every create and edit. Errors are shown with flash messages on the same form, with the typed values kept. Database unique constraints back up the duplicate-name checks.
- Recording a Swipe on a Dish the Student has already swiped updates the existing Swipe's verdict rather than adding a second row.
- The deck picks one Dish at random from the current Student's unswiped Dishes that carry **every** selected Tag and are at a Location in the selected Area, if one is chosen.
- The Shortlist orders Locations by number of Likes, most first, with ties broken by Location name. Dishes within a Location are ordered by name.
- The Area and Tag filters are carried in the deck page's URL query string, so they survive each Swipe's redirect.
- Every delete and the reset action ask for confirmation before acting.
- Prices are shown in US dollars, for example $8.50.

### Data

- The schema file creates the database tables with all primary keys, foreign keys and constraints above.
- The seed file loads about 8 real Locations split across both Areas (campus dining venues and downtown Blacksburg restaurants), about 40 Dishes typical of each place with approximate prices, the 4 Tags with plausible assignments, and 3 Students with a mix of Like and Pass Swipes.

## Testing Decisions

- **What makes a good test:** each test exercises behavior a user could observe, through an HTTP request, and checks the response (page content, flash messages, redirects) and the resulting database state. Tests don't call internal helper functions or assert on SQL text, so the implementation can be refactored without breaking them.
- **The seam:** Flask's test client, against a real MySQL test database. Before each test, the test database is rebuilt from the schema and seed files, so every test starts from the same known data. There are no mocks, so foreign keys, unique constraints and cascades are tested for real. MySQL must be running to run the tests.
- **What's tested:**
  - Student validation: empty, too long and duplicate names are each rejected with a message and nothing saved; a valid name is saved.
  - Location validation, and the refusal to delete a Location that has Dishes.
  - Dish validation: each price rule, the empty name, the empty description, duplicate names at the same Location, and the same name allowed at a different Location.
  - Deck: only unswiped Dishes appear; Tag filters require every selected Tag; the Area filter works; combined filters work; the "seen everything" and "no matches" messages appear in the right cases.
  - Swipes: a second Swipe on the same Dish updates the first; reset clears only the current Student's Passes and keeps their Likes and other Students' Swipes.
  - Shortlist: only Likes appear, grouped and ordered as specified; flipping and removing a Swipe work; "Decide for me" picks only from the current Student's Likes and handles an empty Shortlist.
  - Cascades: deleting a Student or a Dish removes the related Swipes.
  - Current Student: the deck and Shortlist pages ask for a profile when none is chosen.
- **Prior art:** the template has no tests, so these are the first. They use pytest and Flask's standard test client.

## Out of Scope

- Passwords, login and any admin role. Anyone using the app can edit anything.
- Dated menus, meal periods (breakfast, lunch, dinner) and opening hours.
- Fetching or scraping menus from VT Dining Services or restaurant websites. The Catalog is entered by hand.
- Any recommendation algorithm or machine learning beyond the Shortlist's ordering and the random "Decide for me" pick.
- Photos of Dishes, or any file uploads.
- Drag-to-swipe gestures or animations. Swiping is two buttons.
- Screens for creating, editing or deleting Tags.
- Social features: friends, shared Shortlists, group decisions.
- Payments, ordering, maps, directions and paid external APIs.
- Deployment. The app runs locally only.

## Further Notes

- **Decisions made while writing this PRD, not settled in the grill.** Review these first:
  - A Location's name is required, but not required to be unique.
  - Tags are assigned to a Dish with checkboxes on the Dish form.
  - The deck says "no Dishes match these filters" when filters, not a finished deck, cause the empty page.
  - A deleted Student who is still selected in the session is cleared from it.
  - The template's Northwind demo pages are removed.
- The domain vocabulary is defined in `CONTEXT.md`: Location, Area, Dish, Tag, Student, Swipe, Shortlist and Catalog.
- The idea is inspired by an existing "swipe on dining hall food" project for another university. No code from it is used.
