# Hokie House Swiper

Finding off-campus housing in Blacksburg means comparing dozens of complexes, each with several floor plans at
different rents. Hokie House Swiper narrows them down. You swipe **Like** or **Pass** on Floor plans one at a time,
by dragging the card or with the buttons. Your Likes collect on one page, sorted cheapest first, with your Passes a tap away. **Roommate match**
shows the Floor plans you and a roommate both Liked: the places worth touring together.

Built with Flask and MySQL for BIT 4444, through spec-driven development with an AI coding agent. It is phone-first:
on a phone the main screens sit in a tab bar at the bottom, and on a laptop they move to a top bar.

**Video:** _TODO: add the video link_

**AI tool:** Claude Code with Claude Opus

## Setup from a fresh clone

You need Docker and the course's MySQL container, listening on port **3309** (root password `change-me`).

1. **Load the schema, then the seed data.** Either open `db/schema.sql` and then `db/seed.sql` in MySQL Workbench
   and run each one, or from a terminal in the project folder:

   PowerShell:
   ```powershell
   Get-Content db/schema.sql | docker exec -i mysql mysql -uroot -pchange-me
   Get-Content db/seed.sql   | docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper
   ```
   macOS, Linux or Git Bash:
   ```bash
   docker exec -i mysql mysql -uroot -pchange-me < db/schema.sql
   docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper < db/seed.sql
   ```
   (`mysql` is the name of the MySQL container; use yours if it differs.) This creates the `hokie_house_swiper`
   database with 19 places (apartments, townhouses, houses and duplexes), 54 Floor plans, 5 Amenities and 3
   Students whose Likes overlap, in one House hunt. Running both files again resets it to the demo data.

   **Already set up from an earlier version?** Instead of resetting, run the upgrade scripts once each. They add
   the home types, the new places, House hunts, map locations and bus stops, and keep your Students and Swipes:
   ```bash
   docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper < db/upgrade-home-types.sql
   docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper < db/upgrade-house-hunts.sql
   docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper < db/upgrade-map.sql
   docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper < db/upgrade-bus-stops.sql
   ```

2. **Run the app (one command):**
   ```bash
   docker build -t hokie-house-swiper . && docker run --rm -p 5005:5005 hokie-house-swiper
   ```
   Then open http://localhost:5005. To try the phone layout on a laptop, open your browser's device toolbar
   (F12, then Ctrl+Shift+M) and pick a phone.

The database settings can be changed with the environment variables `DB_HOST` (default `host.docker.internal`),
`DB_PORT` (3309), `DB_USER` (root), `DB_PASSWORD` (change-me) and `DB_NAME` (hokie_house_swiper), for example
`docker run -e DB_PASSWORD=secret ...`.

## Running the tests

The tests drive the app through Flask's test client against a real MySQL database, `hokie_house_swiper_test`,
which they rebuild from `db/schema.sql` and `db/seed.sql` before every test. MySQL must be running.

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # macOS/Linux: .venv/bin/python
.venv/Scripts/python -m pytest
```

The drag gesture submits the same form as the Like and Pass buttons, so the HTTP tests cover what a swipe records.
The gesture itself was checked in a real browser at phone size.

## Using the app

1. **Choose who's swiping** in Settings, from the menu under your name at the top right. That menu also has
   Complexes, Floor plans and Students. Settings also has Light, Dark or System appearance.
2. **Deck:** drag the card right to Like or left to Pass, or use the buttons (the arrow keys work too). A short drag
   snaps back. Filters: Amenities (a plan must have every one you tick), Commute, type (Apartment, Townhouse,
   House or Duplex), maximum rent per person, and number of bedrooms. They combine and stay set while you swipe. When you are caught up, a "More places on the way" card offers to reset your
   Passes; your Likes stay.
3. **Likes:** your Likes, cheapest or priciest first, and a Passed view. Move a plan between them, or undo it to send it back
   to the deck.
4. **Match:** two views.
   - **House hunt:** look as a group. Start one, name it and choose who's in. Each member sets a budget only they
     can see. **Swipe for the group** shows only places with a bedroom for everyone, within the lowest budget. The
     group list shows every place anyone Liked, labelled Everyone Liked, Waiting on…, …passed or Split, with the
     most agreed first.
   - **One roommate:** your roommates as cards, each with how many places you both Liked. Pick one to see those
     places, cheapest first, with addresses for touring.
5. **Route to campus:** tap any place on your Likes (or "x.x mi to campus" on a deck card) to see it on a map
   with the fastest way to the Drillfield: drive and walk times with the routes drawn, a Bus option that opens
   Google Maps transit directions, and the nearest Blacksburg Transit stops with their walking time. Choose
   another place in the list beside the map to compare.
6. **Menu under your name:** add, edit and delete Complexes (with an optional map location), Floor plans and Students, and open Settings.

## Repository layout

| Path | Contents |
|---|---|
| `app/` | Flask app: routes in `views.py`, database helpers in `db.py`, templates, CSS and the drag script in `static/js/swipe.js` |
| `db/` | `schema.sql` and `seed.sql` |
| `tests/` | pytest tests |
| `issues/` | The implementation issues, one markdown file each (`issues/archive-food/` holds the food version's) |
| `docs/prd.md` | Product requirements |
| `docs/grill-transcript.md` | The design interview that produced the PRD (part 2 is the housing pivot) |
| `docs/decisions.md` | Decisions where I overrode the agent's recommendation |
| `docs/prd-changelog.md` | My edits to the AI-generated PRD |
| `docs/defects.md` | Defects I caught in the agent's work, and their fixes |
| `docs/reflection.md` | Reflection |
| `docs/archive/` | The food version's PRD, from before the pivot |
| `CONTEXT.md` | Glossary of domain terms |

## Credits

Based on the AppSeed Flask template used in class. Map data and bus stops © OpenStreetMap contributors (ODbL), shown with Leaflet; drive and walk times come from the OSRM routing service at routing.openstreetmap.de; complex locations were looked up on OpenStreetMap. The Complexes and their addresses are real Blacksburg student
housing, but the Floor plans, rents and Amenities are **demo data**: rents are approximate per-person figures and
Amenities are illustrative. Confirm everything with each Complex before signing a lease.
