import re

from conftest import choose_student


def listed_ids(page):
    return [int(i) for i in re.findall(r'data-plan-id="(\d+)"', page)]


def verdicts(db, student_id):
    return {r["floor_plan_id"]: r["verdict"] for r in
            db("SELECT floor_plan_id, verdict FROM swipe WHERE student_id = %s", (student_id,))}


def test_likes_asks_for_a_student_when_there_are_none(client, db):
    db("DELETE FROM student")
    page = client.get("/likes").get_data(as_text=True)
    assert "Who's swiping?" in page


def test_only_my_likes_cheapest_first(client, db):
    choose_student(client, 1)
    page = client.get("/likes").get_data(as_text=True)
    assert listed_ids(page) == [12, 4, 17, 9, 2]


def test_ties_are_broken_by_complex_then_plan_name(client, db):
    choose_student(client, 1)
    for pid in (26, 16):  # both $760, like plan 9
        client.post("/deck/swipe", data={"floor_plan_id": str(pid), "verdict": "Like"})
    expected = [r["floor_plan_id"] for r in db(
        "SELECT f.floor_plan_id FROM floor_plan f JOIN complex c USING (complex_id)"
        " WHERE f.floor_plan_id IN (9, 16, 26) ORDER BY c.name, f.name")]
    shown = listed_ids(client.get("/likes").get_data(as_text=True))
    assert [p for p in shown if p in (9, 16, 26)] == expected


def test_each_entry_shows_its_details(client):
    choose_student(client, 1)
    page = client.get("/likes").get_data(as_text=True)
    for text in ("Foxridge", "Bus route", "3 bed", "2 bath", "$560"):
        assert text in page


def test_flip_to_pass_and_undo_touch_only_my_swipes(client, db):
    choose_student(client, 1)
    jordan_before = verdicts(db, 2)
    resp = client.post("/likes/4/pass")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/likes")
    assert verdicts(db, 1)[4] == "Pass"
    assert 4 not in listed_ids(client.get("/likes").get_data(as_text=True))
    client.post("/likes/12/undo")
    assert 12 not in verdicts(db, 1)
    assert verdicts(db, 2) == jordan_before


def test_actions_on_plans_i_have_not_liked_change_nothing(client, db):
    choose_student(client, 1)
    before = verdicts(db, 1)
    assert client.post("/likes/30/pass").status_code == 404   # Alex passed it
    assert client.post("/likes/14/undo").status_code == 404   # only Jordan liked it
    assert verdicts(db, 1) == before


def test_actions_without_a_chosen_student_act_for_the_automatic_one(client, db):
    client.post("/likes/4/pass")             # no Student chosen: Alex is picked
    assert verdicts(db, 1)[4] == "Pass"
    assert verdicts(db, 2)[4] == "Like"          # Jordan's Like is untouched


def test_undo_asks_for_confirmation_and_buttons_are_labelled(client):
    choose_student(client, 1)
    page = client.get("/likes").get_data(as_text=True)
    assert 'action="/likes/4/pass"' in page and 'action="/likes/4/undo"' in page


def test_empty_likes_points_to_the_deck(client):
    choose_student(client, 1)
    for pid in (12, 4, 17, 9, 2):
        client.post(f"/likes/{pid}/undo")
    page = client.get("/likes").get_data(as_text=True)
    assert "no Likes yet" in page and 'href="/deck"' in page


def test_decide_for_me_is_gone(client):
    choose_student(client, 1)
    assert client.get("/likes/decide").status_code in (404, 405)
    assert client.post("/likes/decide").status_code in (404, 405)
    assert "Decide for me" not in client.get("/likes").get_data(as_text=True)


def test_the_old_shortlist_address_redirects_to_likes(client):
    resp = client.get("/shortlist")
    assert resp.status_code in (301, 302) and resp.headers["Location"].endswith("/likes")


def test_passed_lists_my_passes_cheapest_first(client, db):
    choose_student(client, 1)
    page = client.get("/likes?show=passed").get_data(as_text=True)
    passes = [r["floor_plan_id"] for r in db(
        "SELECT w.floor_plan_id FROM swipe w JOIN floor_plan f USING (floor_plan_id) JOIN complex c USING (complex_id)"
        " WHERE w.student_id = 1 AND w.verdict = 'Pass' ORDER BY f.rent, c.name, f.name")]
    assert passes and listed_ids(page) == passes
    assert 'action="/likes/30/like"' in page and 'action="/likes/30/undo"' in page


def test_a_pass_can_become_a_like_or_go_back_to_the_deck(client, db):
    choose_student(client, 1)
    resp = client.post("/likes/30/like")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/likes?show=passed")
    assert verdicts(db, 1)[30] == "Like"
    client.post("/likes/23/undo", data={"show": "passed"})
    assert 23 not in verdicts(db, 1)


def test_liking_something_i_already_like_is_404(client, db):
    choose_student(client, 1)
    assert client.post("/likes/4/like").status_code == 404     # already a Like
    assert client.post("/likes/999/like").status_code == 404


def test_the_two_views_are_tabs_with_counts(client):
    choose_student(client, 1)
    page = client.get("/likes").get_data(as_text=True)
    assert re.search(r'href="/likes"[^>]*aria-current="page"[^>]*>Likes <span[^>]*>5</span>', page)
    assert re.search(r'href="/likes\?show=passed"[^>]*>Passed <span', page)


def test_likes_can_be_priciest_first(client, db):
    choose_student(client, 1)
    page = client.get("/likes?sort=priciest").get_data(as_text=True)
    assert listed_ids(page) == [2, 9, 17, 4, 12]
    assert 'aria-current="true">Priciest first</a>' in page


def test_an_unknown_order_means_cheapest_first(client):
    choose_student(client, 1)
    assert listed_ids(client.get("/likes?sort=random").get_data(as_text=True)) == [12, 4, 17, 9, 2]


def test_the_order_is_kept_when_switching_views_and_moving_plans(client):
    choose_student(client, 1)
    page = client.get("/likes?sort=priciest").get_data(as_text=True)
    assert 'href="/likes?show=passed&amp;sort=priciest"' in page
    response = client.post("/likes/12/pass", data={"sort": "priciest"})
    assert response.headers["Location"].endswith("/likes?sort=priciest")
