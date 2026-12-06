import re

from conftest import choose_student


def picked_id(page):
    match = re.search(r'data-pick-id="(\d+)"', page)
    return int(match.group(1)) if match else None


def test_shortlist_offers_decide_for_me(client):
    choose_student(client, 1)
    assert 'href="/shortlist/decide"' in client.get("/shortlist").get_data(as_text=True)


def test_pick_is_always_one_of_the_students_likes(client, db):
    choose_student(client, 1)
    likes = {r["dish_id"] for r in db("SELECT dish_id FROM swipe WHERE student_id = 1 AND verdict = 'Like'")}
    picks = {picked_id(client.get("/shortlist/decide").get_data(as_text=True)) for _ in range(15)}
    assert None not in picks
    assert picks <= likes


def test_pick_page_shows_details_and_pick_again(client, db):
    choose_student(client, 1)
    page = client.get("/shortlist/decide").get_data(as_text=True)
    dish = db("SELECT d.name, l.name AS loc, l.area, d.price FROM dish d JOIN location l USING (location_id)"
              " WHERE dish_id = %s", (picked_id(page),))[0]
    assert dish["name"] in page and dish["area"] in page
    assert f"${dish['price']:.2f}" in page
    assert "Pick again" in page


def test_empty_shortlist_returns_with_a_message(client):
    client.post("/students/new", data={"display_name": "Newbie"})
    choose_student(client, 4)
    resp = client.get("/shortlist/decide", follow_redirects=True)
    page = resp.get_data(as_text=True)
    assert "Like some Dishes first" in page
    assert "Decide for me" not in page or 'href="/shortlist/decide"' not in page


def test_decide_asks_for_a_student_when_none_is_chosen(client):
    assert "Who's swiping?" in client.get("/shortlist/decide").get_data(as_text=True)
