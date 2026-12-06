import pytest

VALID = {"name": "2x2 Deluxe", "complex_id": "4", "beds": "2", "baths": "2", "rent": "699",
         "description": "Corner unit with a balcony.", "amenities": ["1", "5"]}


def form(**overrides):
    data = dict(VALID)
    data.update(overrides)
    return data


def plan_count(db):
    return len(db("SELECT * FROM floor_plan"))


def test_list_shows_complex_commute_layout_rent_and_amenities(client):
    page = client.get("/floor-plans").get_data(as_text=True)
    assert "Foxridge" in page and "Bus route" in page
    assert "$480" in page and "Pet-friendly" in page
    assert "4 bed" in page


def test_adding_a_valid_floor_plan_with_amenities(client, db):
    client.post("/floor-plans/new", data=VALID)
    plan = db("SELECT * FROM floor_plan WHERE name = '2x2 Deluxe'")
    assert plan and plan[0]["beds"] == 2 and str(plan[0]["rent"]) == "699.00"
    ams = db("SELECT amenity_id FROM floor_plan_amenity WHERE floor_plan_id = %s ORDER BY amenity_id",
             (plan[0]["floor_plan_id"],))
    assert [a["amenity_id"] for a in ams] == [1, 5]


@pytest.mark.parametrize("overrides, message", [
    ({"name": " "}, "Please enter a name for the Floor plan."),
    ({"name": "n" * 101}, "100 characters or fewer"),
    ({"description": ""}, "Please enter a description"),
    ({"complex_id": ""}, "Please choose a Complex."),
    ({"complex_id": "999"}, "Please choose a Complex."),
    ({"beds": ""}, "Beds must be a whole number from 1 to 6."),
    ({"beds": "0"}, "Beds must be a whole number from 1 to 6."),
    ({"beds": "7"}, "Beds must be a whole number from 1 to 6."),
    ({"beds": "2.5"}, "Beds must be a whole number from 1 to 6."),
    ({"baths": "0.5"}, "Baths must be from 1 to 6, in half steps"),
    ({"baths": "2.25"}, "Baths must be from 1 to 6, in half steps"),
    ({"baths": "lots"}, "Baths must be from 1 to 6, in half steps"),
    ({"rent": ""}, "Please enter the rent per person."),
    ({"rent": "cheap"}, "Rent must be a number"),
    ({"rent": "199.99"}, "between $200 and $2,500"),
    ({"rent": "2500.01"}, "between $200 and $2,500"),
    ({"rent": "650.505"}, "two decimal places"),
    ({"name": "4x2", "complex_id": "4"}, "already has a Floor plan called"),
])
def test_invalid_floor_plan_is_rejected_with_message(client, db, overrides, message):
    page = client.post("/floor-plans/new", data=form(**overrides)).get_data(as_text=True)
    assert message in page
    assert plan_count(db) == 54


def test_boundaries_are_accepted(client, db):
    client.post("/floor-plans/new", data=form(name="A", beds="1", baths="1", rent="200"))
    client.post("/floor-plans/new", data=form(name="B", beds="6", baths="5.5", rent="2500.00"))
    assert plan_count(db) == 56


def test_same_name_at_a_different_complex_is_accepted(client, db):
    client.post("/floor-plans/new", data=form(name="4x2", complex_id="3"))
    assert len(db("SELECT * FROM floor_plan WHERE name = '4x2'")) == 5


def test_rejected_form_keeps_typed_values(client):
    page = client.post("/floor-plans/new", data=form(rent="-3")).get_data(as_text=True)
    assert 'value="2x2 Deluxe"' in page and 'value="-3"' in page
    assert "Corner unit with a balcony." in page
    assert '<option value="4" selected' in page
    assert 'value="1" checked' in page and 'value="5" checked' in page


def test_editing_moves_complex_and_changes_amenities(client, db):
    client.post("/floor-plans/13/edit", data=form(name="4x2 Townhouse", complex_id="8", amenities=["2"]))
    plan = db("SELECT * FROM floor_plan WHERE floor_plan_id = 13")[0]
    assert plan["complex_id"] == 8
    assert [a["amenity_id"] for a in db("SELECT amenity_id FROM floor_plan_amenity WHERE floor_plan_id = 13")] == [2]


def test_editing_a_missing_plan_is_404(client):
    assert client.get("/floor-plans/999/edit").status_code == 404


def test_deleting_a_plan_removes_its_amenities_and_swipes(client, db):
    assert db("SELECT * FROM swipe WHERE floor_plan_id = 4")
    client.post("/floor-plans/4/delete")
    assert not db("SELECT * FROM floor_plan WHERE floor_plan_id = 4")
    assert not db("SELECT * FROM floor_plan_amenity WHERE floor_plan_id = 4")
    assert not db("SELECT * FROM swipe WHERE floor_plan_id = 4")


def test_complex_page_links_to_its_plans(client):
    page = client.get("/complexes/4").get_data(as_text=True)
    assert 'href="/floor-plans/13/edit"' in page
    assert 'href="/floor-plans/new?complex_id=4"' in page


def test_moving_a_plan_onto_a_name_already_used_there_is_refused(client, db):
    page = client.post("/floor-plans/13/edit", data=form(name="4x2", complex_id="8")).get_data(as_text=True)
    assert "already has a Floor plan called" in page
    assert db("SELECT complex_id FROM floor_plan WHERE floor_plan_id = 13")[0]["complex_id"] == 4
