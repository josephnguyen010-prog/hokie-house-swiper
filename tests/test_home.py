import pymysql
import pytest


def test_home_shows_app_name_and_catalog_counts(client):
    page = client.get("/").get_data(as_text=True)
    assert "Hokie House Swiper" in page
    assert "19 Complexes" in page
    assert "54 Floor plans" in page
    assert "3 Students" in page


def test_food_pages_are_gone(client):
    for url in ("/dishes", "/locations", "/shortlist/decide"):
        assert client.get(url).status_code == 404


def test_seed_uses_every_commute_and_amenity(db):
    commutes = {r["commute"] for r in db("SELECT DISTINCT commute FROM complex")}
    assert commutes == {"Walk to campus", "Bus route", "Car needed"}
    assert len(db("SELECT DISTINCT amenity_id FROM floor_plan_amenity")) == 5
    assert not db("SELECT * FROM floor_plan WHERE TRIM(description) = ''")


@pytest.mark.parametrize("beds, baths, rent", [
    (0, 1.0, 500), (7, 1.0, 500),          # beds out of range
    (2, 0.5, 500), (2, 2.3, 500),          # baths out of range or not a half step
    (2, 2.0, 199.99), (2, 2.0, 2500.01),   # rent out of range
])
def test_schema_rejects_impossible_floor_plans(client, db, beds, baths, rent):
    with pytest.raises(pymysql.err.OperationalError):
        db("INSERT INTO floor_plan (complex_id, name, beds, baths, rent, description)"
           " VALUES (1, 'Bad', %s, %s, %s, 'x')", (beds, baths, rent))
