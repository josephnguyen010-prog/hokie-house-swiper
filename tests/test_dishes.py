import pytest

VALID = {"name": "Veggie Sub", "location_id": "2", "price": "7.25",
         "description": "Toasted with peppers.", "tags": ["1", "2"]}


def form(**overrides):
    data = dict(VALID)
    data.update(overrides)
    return data


def dish_count(db):
    return len(db("SELECT * FROM dish"))


def test_dishes_page_lists_location_area_price_and_tags(client):
    page = client.get("/dishes").get_data(as_text=True)
    assert "Falafel Bowl" in page
    assert "Owens Food Court" in page
    assert "$7.25" in page
    assert "Halal" in page


def test_adding_a_valid_dish_saves_it_with_tags(client, db):
    client.post("/dishes/new", data=VALID)
    dish = db("SELECT * FROM dish WHERE name = 'Veggie Sub'")
    assert dish and str(dish[0]["price"]) == "7.25"
    tags = db("SELECT tag_id FROM dish_tag WHERE dish_id = %s ORDER BY tag_id", (dish[0]["dish_id"],))
    assert [t["tag_id"] for t in tags] == [1, 2]


def test_description_is_required_for_people_with_allergies(client, db):
    for blank in ("", "   "):
        page = client.post("/dishes/new", data=form(description=blank)).get_data(as_text=True)
        assert "Please enter a description" in page
    assert dish_count(db) == 40


def test_editing_to_an_empty_description_is_rejected(client, db):
    page = client.post("/dishes/2/edit", data=form(name="Margherita Flatbread", location_id="1",
                                                   description="")).get_data(as_text=True)
    assert "Please enter a description" in page
    assert db("SELECT description FROM dish WHERE dish_id = 2")[0]["description"]


def test_every_seeded_dish_has_a_description(db):
    assert not db("SELECT * FROM dish WHERE description IS NULL OR TRIM(description) = ''")


@pytest.mark.parametrize("overrides, message", [
    ({"name": "  "}, "Please enter a Dish name."),
    ({"price": ""}, "Please enter a price."),
    ({"price": "cheap"}, "Price must be a number"),
    ({"price": "-1"}, "between $0.00 and $100.00"),
    ({"price": "100.01"}, "between $0.00 and $100.00"),
    ({"price": "8.505"}, "two decimal places"),
    ({"price": "NaN"}, "Price must be a number"),
    ({"location_id": ""}, "Please choose a Location."),
    ({"location_id": "999"}, "Please choose a Location."),
    ({"name": "Falafel Bowl"}, "already has a Dish called"),
    ({"name": "q" * 101}, "100 characters or fewer"),
])
def test_invalid_dish_is_rejected_with_message(client, db, overrides, message):
    page = client.post("/dishes/new", data=form(**overrides)).get_data(as_text=True)
    assert message in page
    assert dish_count(db) == 40


def test_rejected_dish_keeps_typed_values(client):
    page = client.post("/dishes/new", data=form(price="-3")).get_data(as_text=True)
    assert 'value="Veggie Sub"' in page
    assert 'value="-3"' in page
    assert "Toasted with peppers." in page
    assert '<option value="2" selected' in page
    assert 'value="1" checked' in page


def test_boundary_prices_are_accepted(client, db):
    client.post("/dishes/new", data=form(name="Free Water", price="0"))
    client.post("/dishes/new", data=form(name="Catering Tray", price="100.00"))
    assert dish_count(db) == 42


def test_same_name_at_a_different_location_is_accepted(client, db):
    client.post("/dishes/new", data=form(name="Falafel Bowl", location_id="5"))
    assert len(db("SELECT * FROM dish WHERE name = 'Falafel Bowl'")) == 2


def test_editing_moves_location_and_changes_tags(client, db):
    client.post("/dishes/2/edit", data=form(name="Margherita Flatbread", location_id="4", tags=["3"]))
    dish = db("SELECT * FROM dish WHERE dish_id = 2")[0]
    assert dish["location_id"] == 4
    assert [t["tag_id"] for t in db("SELECT tag_id FROM dish_tag WHERE dish_id = 2")] == [3]


def test_editing_keeps_own_name_but_rejects_another_dishes_name(client, db):
    client.post("/dishes/1/edit", data=form(name="Chicken Tikka Masala Bowl", location_id="1"))
    page = client.post("/dishes/1/edit", data=form(name="Margherita Flatbread", location_id="1")).get_data(as_text=True)
    assert "already has a Dish called" in page
    assert db("SELECT name FROM dish WHERE dish_id = 1")[0]["name"] == "Chicken Tikka Masala Bowl"


def test_editing_a_missing_dish_is_404(client):
    assert client.get("/dishes/999/edit").status_code == 404


def test_deleting_a_dish_removes_its_tags_and_swipes(client, db):
    assert db("SELECT * FROM swipe WHERE dish_id = 1")
    client.post("/dishes/1/delete")
    assert not db("SELECT * FROM dish WHERE dish_id = 1")
    assert not db("SELECT * FROM dish_tag WHERE dish_id = 1")
    assert not db("SELECT * FROM swipe WHERE dish_id = 1")
