VALID = {"name": "Maple Ridge", "address": "100 Maple Dr, Blacksburg, VA 24060", "commute": "Bus route",
         "home_type": "Townhouse"}


def form(**overrides):
    data = dict(VALID)
    data.update(overrides)
    return data


def complex_count(db):
    return len(db("SELECT * FROM complex"))


def test_list_shows_commute_address_and_plan_count(client):
    page = client.get("/complexes").get_data(as_text=True)
    assert "Foxridge" in page and "750 Hethwood Blvd" in page
    assert "Walk to campus" in page and "Car needed" in page
    assert 'data-plan-count="5"' in page          # Foxridge has 5 Floor plans


def test_detail_lists_its_floor_plans(client):
    page = client.get("/complexes/1").get_data(as_text=True)
    assert "Furnished Studio" in page and "Studio Plus" in page
    assert "4x2 Renovated" not in page


def test_missing_complex_is_404(client):
    assert client.get("/complexes/999").status_code == 404


def test_adding_a_valid_complex(client, db):
    client.post("/complexes/new", data=VALID)
    row = db("SELECT * FROM complex WHERE name = 'Maple Ridge'")
    assert row and row[0]["commute"] == "Bus route" and row[0]["address"].startswith("100 Maple")


def test_each_missing_field_has_its_own_message_and_values_are_kept(client, db):
    cases = [
        (form(name=" "), "Please enter a name for the Complex."),
        (form(address=""), "Please enter an address for the Complex."),
        (form(commute=""), "Please choose a Commute"),
        (form(commute="Teleport"), "Please choose a Commute"),
        (form(name="n" * 101), "100 characters or fewer"),
        (form(address="a" * 201), "200 characters or fewer"),
    ]
    for data, message in cases:
        page = client.post("/complexes/new", data=data).get_data(as_text=True)
        assert message in page, message
    page = client.post("/complexes/new", data=form(address="")).get_data(as_text=True)
    assert 'value="Maple Ridge"' in page
    assert '<option value="Bus route" selected' in page
    assert complex_count(db) == 19


def test_editing_a_complex(client, db):
    client.post("/complexes/4/edit", data=form(name="Foxridge Apartments", commute="Bus route",
                                               address="750 Hethwood Blvd, Blacksburg, VA 24060"))
    assert db("SELECT name FROM complex WHERE complex_id = 4")[0]["name"] == "Foxridge Apartments"


def test_editing_applies_validation(client, db):
    page = client.post("/complexes/4/edit", data=form(name="")).get_data(as_text=True)
    assert "Please enter a name for the Complex." in page
    assert db("SELECT name FROM complex WHERE complex_id = 4")[0]["name"] == "Foxridge"


def test_deleting_a_complex_with_floor_plans_is_refused(client, db):
    page = client.post("/complexes/4/delete", follow_redirects=True).get_data(as_text=True)
    assert "Remove its Floor plans first" in page
    assert complex_count(db) == 19


def test_deleting_an_empty_complex_works(client, db):
    client.post("/complexes/new", data=VALID)
    cid = db("SELECT complex_id FROM complex WHERE name = 'Maple Ridge'")[0]["complex_id"]
    client.post(f"/complexes/{cid}/delete")
    assert complex_count(db) == 19


def test_delete_asks_for_confirmation(client):
    assert "confirm(" in client.get("/complexes/6").get_data(as_text=True)
