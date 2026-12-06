def test_locations_page_lists_area_and_dish_count(client):
    page = client.get("/locations").get_data(as_text=True)
    assert "D2 at Dietrick" in page
    assert "Cabo Fish Taco" in page
    assert "On campus" in page and "Downtown" in page
    assert 'data-dish-count="5"' in page


def test_location_page_lists_its_dishes(client):
    page = client.get("/locations/5").get_data(as_text=True)
    assert "Fish Tacos" in page
    assert "Chips and Queso" in page
    assert "Tofu Scramble" not in page


def test_missing_location_is_404(client):
    assert client.get("/locations/999").status_code == 404


def test_adding_a_valid_location(client, db):
    client.post("/locations/new", data={"name": "Next Door Bake Shop", "area": "Downtown"})
    row = db("SELECT * FROM location WHERE name = 'Next Door Bake Shop'")
    assert row and row[0]["area"] == "Downtown"


def test_missing_name_is_rejected_and_area_kept(client, db):
    page = client.post("/locations/new", data={"name": " ", "area": "Downtown"}).get_data(as_text=True)
    assert "Please enter a Location name." in page
    assert '<option value="Downtown" selected' in page
    assert len(db("SELECT * FROM location")) == 8


def test_name_over_100_characters_is_rejected(client, db):
    page = client.post("/locations/new", data={"name": "z" * 101, "area": "Downtown"}).get_data(as_text=True)
    assert "100 characters or fewer" in page
    assert len(db("SELECT * FROM location")) == 8


def test_missing_or_invalid_area_is_rejected_and_name_kept(client, db):
    for area in ("", "Roanoke"):
        page = client.post("/locations/new", data={"name": "Somewhere", "area": area}).get_data(as_text=True)
        assert "Please choose an Area" in page
        assert 'value="Somewhere"' in page
    assert len(db("SELECT * FROM location")) == 8


def test_editing_a_location(client, db):
    client.post("/locations/1/edit", data={"name": "D2", "area": "On campus"})
    assert db("SELECT name FROM location WHERE location_id = 1")[0]["name"] == "D2"


def test_editing_applies_validation(client, db):
    page = client.post("/locations/1/edit", data={"name": "", "area": "On campus"}).get_data(as_text=True)
    assert "Please enter a Location name." in page
    assert db("SELECT name FROM location WHERE location_id = 1")[0]["name"] == "D2 at Dietrick"


def test_deleting_a_location_with_dishes_is_refused(client, db):
    resp = client.post("/locations/1/delete", follow_redirects=True)
    assert "Remove its Dishes first" in resp.get_data(as_text=True)
    assert db("SELECT * FROM location WHERE location_id = 1")
    assert len(db("SELECT * FROM dish WHERE location_id = 1")) == 5


def test_deleting_an_empty_location_works(client, db):
    client.post("/locations/new", data={"name": "Closed Cafe", "area": "Downtown"})
    loc_id = db("SELECT location_id FROM location WHERE name = 'Closed Cafe'")[0]["location_id"]
    client.post(f"/locations/{loc_id}/delete")
    assert not db("SELECT * FROM location WHERE location_id = %s", (loc_id,))
