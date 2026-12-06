from urllib.parse import parse_qs, urlparse

from conftest import choose_student
from test_deck import ids, shown_ids, swiped


def unswiped(db, where, args=None):
    return ids(db, "SELECT floor_plan_id FROM floor_plan JOIN complex USING (complex_id) WHERE " + where, args) - swiped(db)


def test_max_rent_shows_only_plans_at_or_under_it(client, db):
    choose_student(client, 1)
    shown = shown_ids(client, "?max_rent=600", times=20)
    assert None not in shown and shown <= unswiped(db, "rent <= 600")


def test_a_plan_at_exactly_the_max_rent_is_shown(client, db):
    choose_student(client, 1)
    cheapest = db("SELECT MIN(rent) AS r FROM floor_plan WHERE floor_plan_id NOT IN"
                  " (SELECT floor_plan_id FROM swipe WHERE student_id = 1)")[0]["r"]
    at_max = unswiped(db, "rent = %s", (cheapest,))
    shown = shown_ids(client, f"?max_rent={int(cheapest)}", times=10)
    assert at_max and shown == at_max


def test_bedroom_filter_is_exact(client, db):
    choose_student(client, 1)
    shown = shown_ids(client, "?beds=4", times=20)
    assert None not in shown and shown <= unswiped(db, "beds = 4")


def test_all_four_filters_combine_and_survive_a_swipe(client, db):
    choose_student(client, 1)
    query = "?amenity=2&commute=Bus+route&max_rent=775&beds=4"
    allowed = unswiped(db, "commute = 'Bus route' AND rent <= 775 AND beds = 4"
                           " AND floor_plan_id IN (SELECT floor_plan_id FROM floor_plan_amenity WHERE amenity_id = 2)")
    assert allowed
    shown = shown_ids(client, query, times=15)
    assert None not in shown and shown <= allowed
    pid = next(iter(allowed))
    resp = client.post("/deck/swipe", data={"floor_plan_id": str(pid), "verdict": "Like", "amenity": ["2"],
                                            "commute": "Bus route", "max_rent": "775", "beds": "4"})
    params = parse_qs(urlparse(resp.headers["Location"]).query)
    assert params == {"amenity": ["2"], "commute": ["Bus route"], "max_rent": ["775"], "beds": ["4"]}


def test_filter_form_shows_rent_and_beds(client):
    choose_student(client, 1)
    page = client.get("/deck?max_rent=650&beds=3").get_data(as_text=True)
    assert 'name="max_rent"' in page and 'value="650"' in page
    assert '<option value="3" selected' in page


def test_invalid_rent_and_bed_values_are_ignored(client, db):
    choose_student(client, 1)
    for query in ("?max_rent=cheap", "?max_rent=-5", "?max_rent=650.50", "?beds=0", "?beds=9", "?beds=two",
                  "?max_rent=&beds="):
        resp = client.get("/deck" + query)
        assert resp.status_code == 200
        assert "No Floor plans match" not in resp.get_data(as_text=True)


def test_the_price_filter_is_easy_to_find(client):
    from conftest import choose_student
    choose_student(client, 1)
    page = client.get("/deck").get_data(as_text=True)
    assert '<label for="f-max-rent">Max price per month</label>' in page
    assert 'class="price-prefix"' in page
    for p in (500, 600, 700, 800):
        assert f'data-price="{p}"' in page


def test_the_filters_button_shows_the_price_limit(client):
    from conftest import choose_student
    choose_student(client, 1)
    page = client.get("/deck?max_rent=600").get_data(as_text=True)
    assert "<summary>Filters · under $600</summary>" in page
    assert 'data-price="600" aria-pressed="true"' in page
    page = client.get("/deck?max_rent=600&beds=4&commute=Bus+route").get_data(as_text=True)
    assert "<summary>Filters · under $600 · 2 more</summary>" in page
    page = client.get("/deck?beds=4").get_data(as_text=True)
    assert "<summary>Filters · 1 on</summary>" in page
