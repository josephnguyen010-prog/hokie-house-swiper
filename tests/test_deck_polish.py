import re

from conftest import choose_student


def unswiped_plan_liked_by(db, me, other):
    return db("SELECT w.floor_plan_id FROM swipe w WHERE w.student_id = %s AND w.verdict = 'Like'"
              " AND NOT EXISTS (SELECT 1 FROM swipe m WHERE m.student_id = %s AND m.floor_plan_id = w.floor_plan_id)"
              " LIMIT 1", (other, me))[0]["floor_plan_id"]


def unswiped_plan_nobody_liked(db, me):
    return db("SELECT f.floor_plan_id FROM floor_plan f WHERE NOT EXISTS"
              " (SELECT 1 FROM swipe w WHERE w.floor_plan_id = f.floor_plan_id) LIMIT 1")[0]["floor_plan_id"]


def name_of(db, student_id):
    return db("SELECT display_name FROM student WHERE student_id = %s", (student_id,))[0]["display_name"]


def test_liking_a_place_a_roommate_liked_is_a_match(client, db):
    choose_student(client, 1)
    plan = unswiped_plan_liked_by(db, 1, 2)
    page = client.post("/deck/swipe", data={"floor_plan_id": str(plan), "verdict": "Like"},
                       follow_redirects=True).get_data(as_text=True)
    assert "notice-match" in page
    assert f"It's a match with {name_of(db, 2)}" in page
    assert "/match?with=2" in page


def test_passing_on_it_is_not_a_match(client, db):
    choose_student(client, 1)
    plan = unswiped_plan_liked_by(db, 1, 2)
    page = client.post("/deck/swipe", data={"floor_plan_id": str(plan), "verdict": "Pass"},
                       follow_redirects=True).get_data(as_text=True)
    assert "notice-match" not in page


def test_liking_a_place_nobody_else_liked_is_not_a_match(client, db):
    choose_student(client, 1)
    plan = unswiped_plan_nobody_liked(db, 1)
    page = client.post("/deck/swipe", data={"floor_plan_id": str(plan), "verdict": "Like"},
                       follow_redirects=True).get_data(as_text=True)
    assert "notice-match" not in page


def test_messages_are_toasts(client):
    page = client.post("/current-student", data={"student_id": "1", "next": "/"},
                       follow_redirects=True).get_data(as_text=True)
    assert 'class="notices"' in page
    assert "Now swiping as" in page


def test_the_next_cards_peek_out_under_the_top_one(client, db):
    choose_student(client, 1)
    page = client.get("/deck").get_data(as_text=True)
    assert "card-stack behind-2" in page
    assert len(re.findall(r'class="stack-card', page)) == 2


def test_the_last_card_has_nothing_under_it(client, db):
    choose_student(client, 1)
    left = db("SELECT f.floor_plan_id FROM floor_plan f WHERE NOT EXISTS"
              " (SELECT 1 FROM swipe w WHERE w.floor_plan_id = f.floor_plan_id AND w.student_id = 1)")
    for row in left[1:]:
        client.post("/deck/swipe", data={"floor_plan_id": str(row["floor_plan_id"]), "verdict": "Pass"})
    page = client.get("/deck").get_data(as_text=True)
    assert "card-stack behind-0" in page
    assert 'class="stack-card' not in page
