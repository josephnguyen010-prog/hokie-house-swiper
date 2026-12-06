# Hokie Food Swiper

Virginia Tech students have too many options for what to eat. Hokie Food Swiper narrows them down: swipe **Like** or
**Pass** on Dishes from campus dining locations and downtown Blacksburg restaurants, and your Likes become a Shortlist,
grouped by Location, with the place you liked most at the top.

Built with Flask and MySQL for BIT 4444, through spec-driven development with an AI coding agent.

**Video:** _TODO: add the video link_

## Setup from a fresh clone

You need Docker and the course's MySQL container, listening on port **3309** (root password `change-me`).

1. **Load the schema, then the seed data.** Either open `db/schema.sql` and then `db/seed.sql` in MySQL Workbench
   and run each one, or from a terminal in the project folder:

   PowerShell:
   ```powershell
   Get-Content db/schema.sql | docker exec -i mysql mysql -uroot -pchange-me
   Get-Content db/seed.sql   | docker exec -i mysql mysql -uroot -pchange-me
   ```
   macOS, Linux or Git Bash:
   ```bash
   docker exec -i mysql mysql -uroot -pchange-me < db/schema.sql
   docker exec -i mysql mysql -uroot -pchange-me < db/seed.sql
   ```
   (`mysql` is the name of the MySQL container; use yours if it differs.) This creates the `hokie_food_swiper`
   database. Running both files again resets it to the demo data.

2. **Run the app (one command):**
   ```bash
   docker build -t hokie-food-swiper . && docker run --rm -p 5005:5005 hokie-food-swiper
   ```
   Then open http://localhost:5005.

The database settings can be changed with the environment variables `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`
and `DB_NAME`, for example `docker run -e DB_PASSWORD=secret ...`.

## Running the tests

The tests drive the app through Flask's test client against a real MySQL database, `hokie_food_swiper_test`,
which they rebuild from `db/schema.sql` and `db/seed.sql` before every test. MySQL must be running.

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # macOS/Linux: .venv/bin/python
.venv/Scripts/python -m pytest
```

## Using the app

1. Pick yourself from the **Choose a Student** dropdown in the navigation bar, or add a Student first.
2. **Deck:** swipe Like or Pass. Filter by dietary Tag (a Dish must carry every Tag you tick) and by Area.
3. **Shortlist:** your Likes, grouped by Location, most-liked first. Flip a Like to Pass, or undo a Swipe.
4. **Dishes, Locations, Students:** add, edit and delete the Catalog and profiles.

## Repository layout

| Path | Contents |
|---|---|
| `app/` | Flask app: routes in `views.py`, database helpers in `db.py`, templates and static files |
| `db/` | `schema.sql` and `seed.sql` |
| `tests/` | pytest tests |
| `issues/` | The implementation issues, one markdown file each |
| `docs/prd.md` | Product requirements |
| `docs/grill-transcript.md` | The design interview that produced the PRD |
| `docs/decisions.md` | Decisions where I overrode the agent's recommendation |
| `docs/prd-changelog.md` | My edits to the AI-generated PRD |
| `docs/defects.md` | Defects I caught in the agent's work, and their fixes |
| `docs/reflection.md` | Reflection |
| `CONTEXT.md` | Glossary of domain terms |

## Credits

Based on the AppSeed Flask template used in class. The idea is inspired by a "swipe on dining hall food" project for
another university; no code from it is used. The seed data uses real campus dining venues and downtown Blacksburg
restaurants, but Dishes are typical of each place, prices are approximate, and Tags are illustrative. Always confirm
allergens with the restaurant.
