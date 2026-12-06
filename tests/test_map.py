import json
import re

from conftest import choose_student


def map_data(page):
    return json.loads(re.search(r'<script type="application/json" id="map-data">(.*?)</script>', page, re.S).group(1))


def test_the_map_lists_places_nearest_first(client):
    page = client.get("/map").get_data(as_text=True)
    miles = [float(m) for m in re.findall(r'<span class="near-miles">([\d.]+)<small>', page)]
    assert len(miles) == 18
    assert miles == sorted(miles)


def test_distances_are_measured_from_the_drillfield(client):
    points = {p["name"]: p["miles"] for p in map_data(client.get("/map").get_data(as_text=True))["points"]}
    assert 0.3 <= points["Turner NW"] <= 0.6          # a few blocks from campus
    assert 1.7 <= points["Foxridge"] <= 2.1            # out on Hethwood
    assert points["The Chase"] < points["Terrace View"] < points["Hethwood Townhomes"]


def test_the_map_data_has_campus_and_every_mapped_place(client):
    data = map_data(client.get("/map").get_data(as_text=True))
    assert data["campus"]["name"] == "the Drillfield"
    assert len(data["points"]) == 18
    p = data["points"][0]
    assert {"id", "name", "lat", "lng", "commute", "miles", "plans", "url"} <= set(p)


def test_a_place_without_coordinates_is_listed_as_not_on_the_map(client):
    page = client.get("/map").get_data(as_text=True)
    assert "Not on the map yet" in page and "Murril Ln duplexes" in page.split("Not on the map yet")[1]


def test_the_map_can_focus_on_one_place(client):
    data = map_data(client.get("/map?focus=4").get_data(as_text=True))
    assert data["focus"] == 4


def test_the_map_is_a_tab_after_match(client):
    choose_student(client, 1)
    page = client.get("/map").get_data(as_text=True)
    bar = re.search(r'<nav class="tab-bar".*?</nav>', page, re.S).group(0)
    assert re.findall(r'href="([^"]+)"', bar) == ["/likes", "/deck", "/match", "/map"]
    assert re.search(r'href="/map"[^>]*aria-current="page"', bar)
    menu = page[page.index('class="menu-panel"'):]
    assert 'href="/map"' not in menu[:menu.index("</div>")]


def test_the_deck_card_shows_how_far_it_is_from_campus(client, db):
    choose_student(client, 1)
    db("UPDATE complex SET lat = NULL, lng = NULL WHERE complex_id <> 1")
    db("DELETE FROM swipe WHERE student_id = 1")
    db("INSERT INTO swipe (student_id, floor_plan_id, verdict) SELECT 1, floor_plan_id, 'Pass' FROM floor_plan WHERE complex_id <> 1")
    page = client.get("/deck").get_data(as_text=True)
    assert re.search(r'<a class="to-campus" href="/map\?focus=1">0\.\d mi to campus</a>', page)


def test_a_card_without_coordinates_shows_no_distance(client, db):
    choose_student(client, 1)
    db("UPDATE complex SET lat = NULL, lng = NULL")
    page = client.get("/deck").get_data(as_text=True)
    assert "to campus</a>" not in page


def test_complex_pages_show_the_distance(client):
    assert re.search(r'0\.\d mi to campus', client.get("/complexes/1").get_data(as_text=True))
    assert "mi to campus" in client.get("/complexes").get_data(as_text=True)


def form(**overrides):
    data = {"name": "Mapped Place", "address": "1 Test St, Blacksburg, VA", "commute": "Bus route",
            "home_type": "Apartment", "lat": "", "lng": ""}
    data.update(overrides)
    return data


def test_adding_a_complex_with_a_location(client, db):
    client.post("/complexes/new", data=form(lat="37.2300", lng="-80.4200"))
    row = db("SELECT lat, lng FROM complex WHERE name = 'Mapped Place'")[0]
    assert float(row["lat"]) == 37.23 and float(row["lng"]) == -80.42


def test_a_location_is_optional(client, db):
    client.post("/complexes/new", data=form())
    row = db("SELECT lat, lng FROM complex WHERE name = 'Mapped Place'")[0]
    assert row["lat"] is None and row["lng"] is None


def test_half_a_location_is_refused(client, db):
    page = client.post("/complexes/new", data=form(lat="37.23"), follow_redirects=True).get_data(as_text=True)
    assert "Enter both latitude and longitude, or leave both blank." in page
    assert not db("SELECT 1 FROM complex WHERE name = 'Mapped Place'")


def test_an_impossible_location_is_refused(client, db):
    page = client.post("/complexes/new", data=form(lat="137", lng="-80.42"), follow_redirects=True).get_data(as_text=True)
    assert "Latitude must be between -90 and 90" in page
    page = client.post("/complexes/new", data=form(lat="north", lng="-80.42"), follow_redirects=True).get_data(as_text=True)
    assert "Latitude must be between -90 and 90" in page
    assert not db("SELECT 1 FROM complex WHERE name = 'Mapped Place'")


def test_editing_keeps_and_shows_the_location(client):
    page = client.get("/complexes/1/edit").get_data(as_text=True)
    assert re.search(r'name="lat" id="lat" class="form-control" value="37\.\d+"', page)


def test_each_place_has_directions_by_its_commute(client):
    data = map_data(client.get("/map").get_data(as_text=True))
    by_name = {p["name"]: p["directions"] for p in data["points"]}
    assert by_name["Turner NW"].startswith("https://www.google.com/maps/dir/?api=1&destination=37.")
    assert by_name["Turner NW"].endswith("&travelmode=walking")
    assert by_name["Foxridge"].endswith("&travelmode=transit")
    page = client.get("/map").get_data(as_text=True)
    assert page.count('class="near-directions"') == 18


def test_a_complex_page_links_to_directions(client):
    page = client.get("/complexes/4").get_data(as_text=True)
    assert "travelmode=transit" in page and ">Directions</a>" in page
