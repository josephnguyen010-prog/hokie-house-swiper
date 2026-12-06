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


def test_the_map_is_not_a_tab_or_in_the_menu(client):
    choose_student(client, 1)
    page = client.get("/likes").get_data(as_text=True)
    bar = re.search(r'<nav class="tab-bar".*?</nav>', page, re.S).group(0)
    assert 'href="/map"' not in bar
    menu = page[page.index('class="menu-panel"'):]
    assert 'href="/map"' not in menu[:menu.index("</div>")]


def test_the_deck_card_shows_how_far_it_is_from_campus(client, db):
    choose_student(client, 1)
    db("UPDATE complex SET lat = NULL, lng = NULL WHERE complex_id <> 1")
    db("DELETE FROM swipe WHERE student_id = 1")
    db("INSERT INTO swipe (student_id, floor_plan_id, verdict) SELECT 1, floor_plan_id, 'Pass' FROM floor_plan WHERE complex_id <> 1")
    page = client.get("/deck").get_data(as_text=True)
    assert re.search(r'<a class="to-campus" href="/map\?focus=1&amp;from=deck">Directions to campus · 0\.\d mi</a>', page)


def test_a_card_without_coordinates_shows_no_distance(client, db):
    choose_student(client, 1)
    db("UPDATE complex SET lat = NULL, lng = NULL")
    page = client.get("/deck").get_data(as_text=True)
    assert "Directions to campus" not in page


def test_complex_pages_show_the_distance(client):
    assert re.search(r'Directions to campus · 0\.\d mi', client.get("/complexes/1").get_data(as_text=True))
    assert re.search(r'Directions to campus · \d+\.\d mi', client.get("/complexes").get_data(as_text=True))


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


def test_a_complex_page_links_to_directions_on_our_map(client):
    page = client.get("/complexes/1").get_data(as_text=True)
    assert re.search(r'<a class="to-campus" href="/map\?focus=1&amp;from=complexes">Directions to campus · 0\.\d mi</a>', page)
    assert "google.com/maps" not in page


def test_each_place_comes_with_its_nearest_bus_stops(client):
    points = {p["name"]: p for p in map_data(client.get("/map").get_data(as_text=True))["points"]}
    stops = points["Foxridge"]["stops"]
    assert 1 <= len(stops) <= 3
    assert [s["metres"] for s in stops] == sorted(s["metres"] for s in stops)
    assert all(s["metres"] <= 805 and s["name"] for s in stops)       # within half a mile


def test_focusing_a_place_shows_its_trip(client):
    page = client.get("/map?focus=4&from=likes").get_data(as_text=True)
    assert "<h1>Foxridge to campus</h1>" in page
    assert '<a class="back-link" href="/likes">' in page
    trip = page[page.index('id="trip"'):page.index('</section>', page.index('id="trip"'))]
    assert "hidden" not in trip[:40]
    for mode in ("driving", "transit", "walking"):
        assert f"travelmode={mode}" in trip
    assert "min walk</span>" in trip            # its nearest bus stops


def test_the_map_without_a_place_keeps_the_trip_hidden(client):
    page = client.get("/map").get_data(as_text=True)
    assert re.search(r'id="trip" aria-live="polite" hidden', page)


def test_each_like_opens_its_route_to_campus(client):
    choose_student(client, 1)
    page = client.get("/likes").get_data(as_text=True)
    assert re.search(r'<a class="tile-link" href="/map\?focus=\d+&amp;from=likes"', page)
    assert re.search(r'<a class="tile-route" href="/map\?focus=\d+&amp;from=likes">Directions to campus · \d+\.\d mi', page)


DIRECTIONS = r'<a class="tile-route" href="/map\?focus=\d+&amp;from={}">Directions to campus · \d+\.\d mi'


def test_every_place_listing_has_directions_to_campus(client):
    choose_student(client, 1)
    for url, source in [("/", "home"), ("/floor-plans", "floor_plans"), ("/match?with=2", "match"), ("/group", "group")]:
        page = client.get(url).get_data(as_text=True)
        assert re.search(DIRECTIONS.format(source), page), url


def test_no_link_sits_inside_another(client):
    choose_student(client, 1)
    for url in ["/", "/likes", "/floor-plans", "/complexes", "/match?with=2", "/group", "/complexes/1"]:
        page = client.get(url).get_data(as_text=True)
        depth = 0
        for tag in re.findall(r"<a[\s>]|</a>", page):
            depth += 1 if tag != "</a>" else -1
            assert depth <= 1, url


def test_the_complexes_list_has_directions_to_campus(client):
    page = client.get("/complexes").get_data(as_text=True)
    assert re.search(r'<a class="to-campus" href="/map\?focus=\d+&amp;from=complexes">Directions to campus · \d+\.\d mi</a>', page)


def test_the_route_view_leads_back_where_you_came_from(client):
    for source, label in [("likes", "Likes"), ("deck", "Deck"), ("match", "Match"), ("group", "House hunt"),
                          ("home", "Home"), ("floor_plans", "Floor plans"), ("complexes", "Complexes")]:
        page = client.get(f"/map?focus=1&from={source}").get_data(as_text=True)
        assert f'&larr; {label}</a>' in page, source


def test_nearest_stops_are_measured_and_capped():
    from app.views import nearest_stops
    stops = [{"name": "Here", "lat": 37.2273, "lng": -80.4224}, {"name": "Far", "lat": 37.30, "lng": -80.30},
             {"name": "Near", "lat": 37.2290, "lng": -80.4224}]
    found = nearest_stops(37.2273, -80.4224, stops)
    assert [s["name"] for s in found] == ["Here", "Near"]
    assert found[0]["metres"] == 0 and found[0]["minutes"] == 1
