"""Print the demo data and floor plan drawings as JSON, for the browser version.

Reads db/seed.sql with SQLite and the drawings from app/views.py, so no database is needed."""
import json
import pathlib
import sqlite3
import sys
from decimal import Decimal
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with mock.patch("pymysql.connect"):  # the app connects when imported; the drawings don't use it
    from app.views import plan_layout

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.executescript("""
CREATE TABLE complex (complex_id INTEGER PRIMARY KEY, name, address, commute, home_type, lat, lng);
CREATE TABLE floor_plan (floor_plan_id INTEGER PRIMARY KEY, complex_id, name, beds, baths, rent, description);
CREATE TABLE amenity (amenity_id INTEGER PRIMARY KEY, name);
CREATE TABLE floor_plan_amenity (floor_plan_id, amenity_id);
CREATE TABLE student (student_id INTEGER PRIMARY KEY, display_name);
CREATE TABLE swipe (student_id, floor_plan_id, verdict);
CREATE TABLE house_hunt (hunt_id INTEGER PRIMARY KEY, name);
CREATE TABLE hunt_member (student_id, hunt_id, max_rent);
CREATE TABLE bus_stop (osm_id, name, lat, lng);
""")
seed = (ROOT / "db" / "seed.sql").read_text(encoding="utf-8")
db.executescript("\n".join(l for l in seed.splitlines() if not l.upper().startswith("USE ")))


def rows(sql):
    return [dict(r) for r in db.execute(sql)]


plans = rows("SELECT * FROM floor_plan ORDER BY floor_plan_id")
links = rows("SELECT * FROM floor_plan_amenity ORDER BY amenity_id")
for p in plans:
    p["amenity_ids"] = [a["amenity_id"] for a in links if a["floor_plan_id"] == p["floor_plan_id"]]
out = {
    "complexes": rows("SELECT * FROM complex ORDER BY complex_id"),
    "plans": plans,
    "amenities": rows("SELECT * FROM amenity ORDER BY amenity_id"),
    "stops": rows("SELECT name, lat, lng FROM bus_stop"),
    "layouts": {f"{p['beds']}|{p['baths']:g}": plan_layout(p["beds"], Decimal(str(p["baths"]))) for p in plans},
    "start": {
        "students": rows("SELECT * FROM student ORDER BY student_id"),
        "swipes": rows("SELECT * FROM swipe"),
        "hunts": rows("SELECT * FROM house_hunt"),
        "members": rows("SELECT * FROM hunt_member"),
    },
}
sys.stdout.reconfigure(encoding="utf-8")
json.dump(out, sys.stdout, ensure_ascii=False, separators=(",", ":"))
