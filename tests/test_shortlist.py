import html
import re

from conftest import choose_student


def group_order(page):
    return [html.unescape(n) for n in re.findall(r'data-location="([^"]+)"', page)]


def test_shortlist_asks_for_a_student_when_none_is_chosen(client):
    assert "Who's swiping?" in client.get("/shortlist").get_data(as_text=True)


def test_shortlist_shows_only_the_students_likes(client):
    choose_student(client, 1)
    page = client.get("/shortlist").get_data(as_text=True)
    for liked in ("Chicken Tikka Masala Bowl", "Fish Tacos", "Falafel Bowl"):
        assert liked in page
    assert "Burger 37 Classic" not in page       # Alex passed on it
    assert "Milanesa Napolitana" not in page     # Alex passed; Jordan liked it


def test_groups_show_area_and_like_count_ordered_by_count(client):
    choose_student(client, 1)
    page = client.get("/shortlist").get_data(as_text=True)
    assert group_order(page) == ["D2 at Dietrick", "Cabo Fish Taco", "Owens Food Court"]
    assert 'data-like-count="3"' in page
    assert "Downtown" in page and "On campus" in page


def test_ties_are_broken_by_location_name(client):
    choose_student(client, 3)
    page = client.get("/shortlist").get_data(as_text=True)
    assert group_order(page) == ["Gillie's", "Mellow Mushroom", "Owens Food Court", "Turner Place"]


def test_flipping_a_like_to_pass_removes_it(client, db):
    choose_student(client, 1)
    client.post("/shortlist/21/pass")
    assert db("SELECT verdict FROM swipe WHERE student_id = 1 AND dish_id = 21")[0]["verdict"] == "Pass"
    assert "Fish Tacos" not in client.get("/shortlist").get_data(as_text=True)


def test_removing_a_swipe_sends_the_dish_back_to_the_deck(client, db):
    choose_student(client, 1)
    client.post("/shortlist/21/remove")
    assert not db("SELECT * FROM swipe WHERE student_id = 1 AND dish_id = 21")
    assert "Fish Tacos" not in client.get("/shortlist").get_data(as_text=True)


def test_shortlist_actions_only_touch_the_current_students_swipes(client, db):
    choose_student(client, 2)
    client.post("/shortlist/21/remove")   # Alex's Like, not Jordan's
    assert db("SELECT * FROM swipe WHERE student_id = 1 AND dish_id = 21")


def test_empty_shortlist_points_to_the_deck(client):
    client.post("/students/new", data={"display_name": "Newbie"})
    client.post("/current-student", data={"student_id": "4", "next": "/"})
    page = client.get("/shortlist").get_data(as_text=True)
    assert "No Likes yet" in page
    assert 'href="/deck"' in page
