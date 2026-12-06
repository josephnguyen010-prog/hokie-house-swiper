"""Places to live come in types: Apartment, Townhouse, House or Duplex."""
import re

from conftest import choose_student
from test_complexes import form


def test_the_catalog_has_townhouses_houses_and_duplexes(db):
    types = {r["home_type"] for r in db("SELECT DISTINCT home_type FROM complex")}
    assert types == {"Apartment", "Townhouse", "House", "Duplex"}


def test_the_list_and_the_deck_card_show_the_type(client, db):
    assert "Townhouse" in client.get("/complexes").get_data(as_text=True)
    choose_student(client, 1)
    page = client.get("/deck?home_type=House").get_data(as_text=True)
    assert re.search(r'class="plan-complex">House · ', page)


def test_a_complex_needs_a_type(client, db):
    for bad in ("", "Castle"):
        page = client.post("/complexes/new", data=form(home_type=bad), follow_redirects=True).get_data(as_text=True)
        assert "Please choose a type: Apartment, Townhouse, House or Duplex." in page
    assert not db("SELECT * FROM complex WHERE name = 'Maple Ridge'")


def test_saving_and_editing_the_type(client, db):
    client.post("/complexes/new", data=form())
    assert db("SELECT home_type FROM complex WHERE name = 'Maple Ridge'")[0]["home_type"] == "Townhouse"
    client.post("/complexes/4/edit", data=form(name="Foxridge", home_type="Duplex"))
    assert db("SELECT home_type FROM complex WHERE complex_id = 4")[0]["home_type"] == "Duplex"


def test_the_deck_filters_by_type_and_keeps_it(client, db):
    choose_student(client, 3)
    houses = {r["floor_plan_id"] for r in db("SELECT floor_plan_id FROM floor_plan JOIN complex USING (complex_id)"
                                             " WHERE home_type = 'House'")}
    for _ in range(8):
        page = client.get("/deck?home_type=House").get_data(as_text=True)
        pid = int(re.search(r'data-plan-id="(\d+)"', page).group(1))
        assert pid in houses
        assert '<input type="hidden" name="home_type" value="House">' in page


def test_an_unknown_type_is_ignored(client):
    choose_student(client, 1)
    page = client.get("/deck?home_type=Castle").get_data(as_text=True)
    assert "data-plan-id" in page and "Filters ·" not in page
