from urllib.parse import parse_qs, urlparse

from conftest import choose_student
from test_deck import shown_dish_id, swiped_ids

VEGETARIAN, VEGAN, GLUTEN_FREE, HALAL = "1", "2", "3", "4"


def shown_ids(client, query, times=12):
    return {shown_dish_id(client.get("/deck" + query).get_data(as_text=True)) for _ in range(times)}


def ids(db, sql, args=None):
    return {r["dish_id"] for r in db(sql, args)}


def test_one_tag_shows_only_dishes_with_that_tag(client, db):
    choose_student(client, 1)
    halal = ids(db, "SELECT dish_id FROM dish_tag WHERE tag_id = 4")
    assert shown_ids(client, "?tag=4") <= halal - swiped_ids(db, 1)


def test_several_tags_show_only_dishes_with_all_of_them(client, db):
    choose_student(client, 1)
    both = ids(db, "SELECT dish_id FROM dish_tag WHERE tag_id IN (1, 3)"
                   " GROUP BY dish_id HAVING COUNT(*) = 2")
    shown = shown_ids(client, "?tag=1&tag=3", times=20)
    assert None not in shown
    assert shown <= both - swiped_ids(db, 1)


def test_area_shows_only_dishes_in_that_area(client, db):
    choose_student(client, 1)
    downtown = ids(db, "SELECT dish_id FROM dish JOIN location USING (location_id) WHERE area = 'Downtown'")
    shown = shown_ids(client, "?area=Downtown", times=20)
    assert None not in shown and shown <= downtown


def test_tag_and_area_filters_combine(client, db):
    choose_student(client, 1)
    vegan_on_campus = ids(db, "SELECT dish_id FROM dish_tag JOIN dish USING (dish_id)"
                              " JOIN location USING (location_id) WHERE tag_id = 2 AND area = 'On campus'")
    shown = shown_ids(client, "?tag=2&area=On+campus", times=20)
    assert None not in shown
    assert shown <= vegan_on_campus - swiped_ids(db, 1)


def test_filters_survive_a_swipe(client):
    choose_student(client, 1)
    resp = client.post("/deck/swipe", data={"dish_id": "13", "verdict": "Like",
                                            "tag": [VEGETARIAN, GLUTEN_FREE], "area": "Downtown"})
    params = parse_qs(urlparse(resp.headers["Location"]).query)
    assert params["tag"] == [VEGETARIAN, GLUTEN_FREE]
    assert params["area"] == ["Downtown"]


def test_filter_form_shows_current_filters(client):
    choose_student(client, 1)
    page = client.get("/deck?tag=2&area=Downtown").get_data(as_text=True)
    assert 'id="filter-tag2" value="2" checked' in page
    assert '<option value="Downtown" selected' in page


def test_filters_matching_nothing_say_so(client, db):
    choose_student(client, 1)
    for d in ids(db, "SELECT dish_id FROM dish_tag WHERE tag_id = 4"):
        client.post("/deck/swipe", data={"dish_id": str(d), "verdict": "Pass"})
    page = client.get("/deck?tag=4").get_data(as_text=True)
    assert "No Dishes match these filters" in page
    assert "You've seen everything" not in page


def test_unknown_area_and_tags_are_ignored(client):
    choose_student(client, 1)
    page = client.get("/deck?area=Roanoke&tag=99&tag=abc").get_data(as_text=True)
    assert shown_dish_id(page) is not None
