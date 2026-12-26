# Browser version

Hokie House Swiper without a server, for hosting as plain files. It is built from the Flask app's own templates, CSS,
scripts and `db/seed.sql`; only the logic in `app/views.py` is rewritten, in `app.js`. Swipes, Students and House hunts
are kept in the visitor's browser, and places can't be edited.

```bash
cd browser
npm install
npm run build      # writes browser/dist; needs the project's .venv for the drawings, but no database
```

To update the copy on the portfolio, replace its `public/hokie-house-swiper/` folder with `browser/dist`.
