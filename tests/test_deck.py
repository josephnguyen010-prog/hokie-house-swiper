from markupsafe import escape
import re
from urllib.parse import parse_qs, urlparse

from conftest import choose_student


def shown_plan_id(page):
    match = re.search(r'data-plan-id="(\d+)"', page)
    return int(match.group(1)) if match else None


def shown_ids(client, query="", times=12):
    return {shown_plan_id(client.get("/deck" + query).get_data(as_text=True)) for _ in range(times)}


def ids(db, sql, args=None):
    return {r["floor_plan_id"] for r in db(sql, args)}


def swiped(db, student_id=1):
    return ids(db, "SELECT floor_plan_id FROM swipe WHERE student_id = %s", (student_id,))


def swipe_all_remaining(client, db, verdict="Pass"):
    for pid in ids(db, "SELECT floor_plan_id FROM floor_plan") - swiped(db):
        client.post("/deck/swipe", data={"floor_plan_id": str(pid), "verdict": verdict})


def test_deck_asks_for_a_student_when_there_are_none(client, db):
    db("DELETE FROM student")
    page = client.get("/deck").get_data(as_text=True)
    assert "Who's swiping?" in page and "data-plan-id" not in page


def test_card_shows_every_detail(client, db):
    choose_student(client, 1)
    page = client.get("/deck").get_data(as_text=True)
    pid = shown_plan_id(page)
    assert pid is not None and pid not in swiped(db)
    plan = db("SELECT f.*, c.name AS cname, c.commute FROM floor_plan f JOIN complex c USING (complex_id)"
              " WHERE floor_plan_id = %s", (pid,))[0]
    for text in (plan["cname"], plan["name"], plan["commute"], f"{plan['beds']} bed", "/ person"):
        assert str(escape(text)) in page, text      # escaped: "Collegiate Suites &amp; Hunters Ridge"
    assert ">Like<" in page and ">Pass<" in page


def test_swiped_plans_never_appear(client, db):
    choose_student(client, 1)
    assert not (shown_ids(client, times=15) & swiped(db))


def test_like_and_pass_record_and_update_a_swipe(client, db):
    choose_student(client, 1)
    resp = client.post("/deck/swipe", data={"floor_plan_id": "10", "verdict": "Like"})
    assert resp.status_code == 302 and "/deck" in resp.headers["Location"]
    client.post("/deck/swipe", data={"floor_plan_id": "10", "verdict": "Pass"})
    assert [r["verdict"] for r in db("SELECT verdict FROM swipe WHERE student_id = 1 AND floor_plan_id = 10")] == ["Pass"]


def test_invalid_swipes_are_refused(client, db):
    choose_student(client, 1)
    before = len(db("SELECT * FROM swipe"))
    assert client.post("/deck/swipe", data={"floor_plan_id": "10", "verdict": "Love"}).status_code == 400
    assert client.post("/deck/swipe", data={"floor_plan_id": "999", "verdict": "Like"}).status_code == 404
    assert len(db("SELECT * FROM swipe")) == before


def test_swiping_with_no_students_is_refused(client, db):
    db("DELETE FROM student")
    resp = client.post("/deck/swipe", data={"floor_plan_id": "10", "verdict": "Like"}, follow_redirects=True)
    assert "Add a Student before swiping." in resp.get_data(as_text=True)
    assert db("SELECT COUNT(*) AS n FROM swipe")[0]["n"] == 0


def test_amenity_filters_require_every_selected_amenity(client, db):
    choose_student(client, 1)
    both = ids(db, "SELECT floor_plan_id FROM floor_plan_amenity WHERE amenity_id IN (1, 5)"
                   " GROUP BY floor_plan_id HAVING COUNT(*) = 2")
    shown = shown_ids(client, "?amenity=1&amenity=5", times=20)
    assert None not in shown and shown <= both - swiped(db)


def test_commute_filter(client, db):
    choose_student(client, 1)
    walk = ids(db, "SELECT floor_plan_id FROM floor_plan JOIN complex USING (complex_id) WHERE commute = 'Walk to campus'")
    shown = shown_ids(client, "?commute=Walk+to+campus", times=20)
    assert None not in shown and shown <= walk


def test_filters_combine_and_survive_a_swipe(client, db):
    choose_student(client, 1)
    furnished_bus = ids(db, "SELECT floor_plan_id FROM floor_plan_amenity JOIN floor_plan USING (floor_plan_id)"
                            " JOIN complex USING (complex_id) WHERE amenity_id = 2 AND commute = 'Bus route'")
    shown = shown_ids(client, "?amenity=2&commute=Bus+route", times=20)
    assert None not in shown and shown <= furnished_bus - swiped(db)
    resp = client.post("/deck/swipe", data={"floor_plan_id": "16", "verdict": "Like",
                                            "amenity": ["2"], "commute": "Bus route"})
    params = parse_qs(urlparse(resp.headers["Location"]).query)
    assert params["amenity"] == ["2"] and params["commute"] == ["Bus route"]


def test_filter_form_shows_current_filters(client):
    choose_student(client, 1)
    page = client.get("/deck?amenity=3&commute=Car+needed").get_data(as_text=True)
    assert 'id="f-amenity3" value="3" checked' in page
    assert '<option value="Car needed" selected' in page


def test_filters_matching_nothing_left_say_so(client, db):
    choose_student(client, 1)
    for pid in ids(db, "SELECT floor_plan_id FROM floor_plan JOIN complex USING (complex_id) WHERE commute = 'Car needed'"):
        client.post("/deck/swipe", data={"floor_plan_id": str(pid), "verdict": "Pass"})
    page = client.get("/deck?commute=Car+needed").get_data(as_text=True)
    assert "No Floor plans match these filters" in page and "More places on the way" not in page


def test_running_out_says_more_are_coming_and_offers_a_confirmed_reset_of_passes(client, db):
    choose_student(client, 1)
    swipe_all_remaining(client, db)
    page = client.get("/deck").get_data(as_text=True)
    assert "More places on the way" in page
    assert 'action="/deck/reset"' in page and "confirm(" in page and "Reset my Passes" in page


def test_reset_clears_passes_but_keeps_likes_and_other_students(client, db):
    choose_student(client, 1)
    swipe_all_remaining(client, db)
    likes = db("SELECT floor_plan_id FROM swipe WHERE student_id = 1 AND verdict = 'Like' ORDER BY floor_plan_id")
    others = db("SELECT * FROM swipe WHERE student_id <> 1 ORDER BY student_id, floor_plan_id")
    client.post("/deck/reset")
    assert not db("SELECT * FROM swipe WHERE student_id = 1 AND verdict = 'Pass'")
    assert db("SELECT floor_plan_id FROM swipe WHERE student_id = 1 AND verdict = 'Like' ORDER BY floor_plan_id") == likes
    assert db("SELECT * FROM swipe WHERE student_id <> 1 ORDER BY student_id, floor_plan_id") == others
    assert None not in shown_ids(client, times=5)


def test_reset_with_no_passes_says_so(client, db):
    choose_student(client, 1)
    client.post("/deck/reset")
    assert "no Passes to reset" in client.post("/deck/reset", follow_redirects=True).get_data(as_text=True)


def test_deck_loads_the_drag_script_and_hints_but_keeps_its_buttons(client):
    choose_student(client, 1)
    page = client.get("/deck").get_data(as_text=True)
    assert re.search(r'<script src="/static/js/swipe\.js\?v=\d+" defer></script>', page)
    assert 'class="stamp stamp-like"' in page and 'class="stamp stamp-pass"' in page
    assert ">Like<" in page and ">Pass<" in page
    assert client.get("/static/js/swipe.js").status_code == 200


def test_card_draws_the_floor_plan_from_its_beds_and_baths(client, db):
    import math
    choose_student(client, 1)
    for _ in range(6):
        page = client.get("/deck").get_data(as_text=True)
        plan = db("SELECT beds, baths FROM floor_plan WHERE floor_plan_id = %s", (shown_plan_id(page),))[0]
        card = re.search(r'<article class="plan-card".*?</article>', page, re.S).group(0)
        drawing = re.search(r'<svg class="plan-drawing".*?</svg>', card, re.S).group(0)
        assert drawing.count('class="room bed"') == plan["beds"]
        assert drawing.count('class="room bath') == math.ceil(plan["baths"])


def test_the_deck_never_says_how_many_are_left(client):
    choose_student(client, 1)
    page = client.get("/deck").get_data(as_text=True)
    assert "Left to swipe" not in page and " swiped" not in page and "of 54" not in page
    home = client.get("/").get_data(as_text=True)
    assert "left to swipe" not in home and "Swipe the next" not in home and "Start swiping" in home
