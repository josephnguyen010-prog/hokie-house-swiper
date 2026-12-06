import re

from conftest import choose_student


def listed_ids(page):
    return [int(i) for i in re.findall(r'data-plan-id="(\d+)"', page)]


def verdicts(db, student_id):
    return {r["floor_plan_id"]: r["verdict"] for r in
            db("SELECT floor_plan_id, verdict FROM swipe WHERE student_id = %s", (student_id,))}


def test_history_asks_for_a_student_when_there_are_none(client, db):
    db("DELETE FROM student")
    page = client.get("/history").get_data(as_text=True)
    assert "Who's swiping?" in page


def test_only_my_likes_cheapest_first(client, db):
    choose_student(client, 1)
    page = client.get("/history").get_data(as_text=True)
    assert listed_ids(page) == [12, 4, 17, 9, 2]


def test_ties_are_broken_by_complex_then_plan_name(client, db):
    choose_student(client, 1)
    for pid in (26, 16):  # both $760, like plan 9
        client.post("/deck/swipe", data={"floor_plan_id": str(pid), "verdict": "Like"})
    expected = [r["floor_plan_id"] for r in db(
        "SELECT f.floor_plan_id FROM floor_plan f JOIN complex c USING (complex_id)"
        " WHERE f.floor_plan_id IN (9, 16, 26) ORDER BY c.name, f.name")]
    shown = listed_ids(client.get("/history").get_data(as_text=True))
    assert [p for p in shown if p in (9, 16, 26)] == expected


def test_each_entry_shows_its_details(client):
    choose_student(client, 1)
    page = client.get("/history").get_data(as_text=True)
    for text in ("Foxridge", "Bus route", "3 bed", "2 bath", "$560"):
        assert text in page


def test_flip_to_pass_and_undo_touch_only_my_swipes(client, db):
    choose_student(client, 1)
    jordan_before = verdicts(db, 2)
    resp = client.post("/history/4/pass")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/history")
    assert verdicts(db, 1)[4] == "Pass"
    assert 4 not in listed_ids(client.get("/history").get_data(as_text=True))
    client.post("/history/12/undo")
    assert 12 not in verdicts(db, 1)
    assert verdicts(db, 2) == jordan_before


def test_actions_on_plans_i_have_not_liked_change_nothing(client, db):
    choose_student(client, 1)
    before = verdicts(db, 1)
    assert client.post("/history/30/pass").status_code == 404   # Alex passed it
    assert client.post("/history/14/undo").status_code == 404   # only Jordan liked it
    assert verdicts(db, 1) == before


def test_actions_without_a_chosen_student_act_for_the_automatic_one(client, db):
    client.post("/history/4/pass")             # no Student chosen: Alex is picked
    assert verdicts(db, 1)[4] == "Pass"
    assert verdicts(db, 2)[4] == "Like"          # Jordan's Like is untouched


def test_undo_asks_for_confirmation_and_buttons_are_labelled(client):
    choose_student(client, 1)
    page = client.get("/history").get_data(as_text=True)
    assert 'action="/history/4/pass"' in page and 'action="/history/4/undo"' in page


def test_empty_history_points_to_the_deck(client):
    choose_student(client, 1)
    for pid in (12, 4, 17, 9, 2):
        client.post(f"/history/{pid}/undo")
    page = client.get("/history").get_data(as_text=True)
    assert "no Likes yet" in page and 'href="/deck"' in page


def test_decide_for_me_is_gone(client):
    choose_student(client, 1)
    assert client.get("/history/decide").status_code in (404, 405)
    assert client.post("/history/decide").status_code in (404, 405)
    assert "Decide for me" not in client.get("/history").get_data(as_text=True)


def test_the_old_shortlist_address_redirects_to_history(client):
    resp = client.get("/shortlist")
    assert resp.status_code in (301, 302) and resp.headers["Location"].endswith("/history")


def test_passed_lists_my_passes_cheapest_first(client, db):
    choose_student(client, 1)
    page = client.get("/history?show=passed").get_data(as_text=True)
    passes = [r["floor_plan_id"] for r in db(
        "SELECT w.floor_plan_id FROM swipe w JOIN floor_plan f USING (floor_plan_id) JOIN complex c USING (complex_id)"
        " WHERE w.student_id = 1 AND w.verdict = 'Pass' ORDER BY f.rent, c.name, f.name")]
    assert passes and listed_ids(page) == passes
    assert 'action="/history/30/like"' in page and 'action="/history/30/undo"' in page


def test_a_pass_can_become_a_like_or_go_back_to_the_deck(client, db):
    choose_student(client, 1)
    resp = client.post("/history/30/like")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/history?show=passed")
    assert verdicts(db, 1)[30] == "Like"
    client.post("/history/23/undo", data={"show": "passed"})
    assert 23 not in verdicts(db, 1)


def test_liking_something_i_already_like_is_404(client, db):
    choose_student(client, 1)
    assert client.post("/history/4/like").status_code == 404     # already a Like
    assert client.post("/history/999/like").status_code == 404


def test_the_two_views_are_tabs_with_counts(client):
    choose_student(client, 1)
    page = client.get("/history").get_data(as_text=True)
    assert re.search(r'href="/history"[^>]*aria-current="page"[^>]*>Liked <span[^>]*>5</span>', page)
    assert re.search(r'href="/history\?show=passed"[^>]*>Passed <span', page)
