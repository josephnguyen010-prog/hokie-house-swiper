import re

from conftest import choose_student


def test_every_plan_list_draws_each_plan(client, db):
    choose_student(client, 1)
    for url, n in (("/floor-plans", 30), ("/shortlist", 5), ("/match?with=2", 3), ("/complexes/4", 5)):
        page = client.get(url).get_data(as_text=True)
        assert page.count('<svg class="plan-drawing"') == n, url


def test_a_half_bath_is_drawn_as_a_half_bath(client, db):
    db("UPDATE floor_plan SET baths = 1.5 WHERE floor_plan_id = 10")
    page = client.get("/complexes/4").get_data(as_text=True)
    assert 'class="room bath half"' in page


def drawings(page):
    return re.findall(r'<svg class="plan-drawing".*?</svg>', page, re.S)


def labels(svg):
    return re.findall(r'<text[^>]*>([^<]+)</text>', svg)


def test_every_room_is_labelled(client, db):
    # The Edge 4x4 (id 13): four bedrooms, four baths, a living room and a kitchen.
    db("UPDATE floor_plan SET beds = 4, baths = 4.0 WHERE floor_plan_id = 13")
    svg = drawings(client.get("/complexes/4").get_data(as_text=True))
    four_by_four = next(labels(s) for s in svg if 'aria-label="4 bedroom, 4 bath' in s)
    assert [l for l in four_by_four if l.startswith("Bed ")] == ["Bed 1", "Bed 2", "Bed 3", "Bed 4"]
    assert four_by_four.count("Bath") == 4
    assert "Living" in four_by_four and "Kitchen" in four_by_four


def test_a_one_bedroom_is_labelled_bedroom(client):
    page = client.get("/floor-plans").get_data(as_text=True)
    one_beds = [labels(s) for s in drawings(page) if 'aria-label="1 bedroom' in s]
    assert one_beds and all("Bedroom" in n and "Bed 1" not in n for n in one_beds)


def test_drawings_show_doors_windows_and_furniture(client):
    for svg in drawings(client.get("/floor-plans").get_data(as_text=True)):
        assert 'class="doors"' in svg and 'class="windows"' in svg and 'class="furniture"' in svg
