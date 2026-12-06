from conftest import choose_student
from test_deck import shown_dish_id


def swipe_everything(client, db):
    """Pass on every Dish the Student hasn't swiped yet, keeping existing Likes."""
    for d in db("SELECT dish_id FROM dish WHERE dish_id NOT IN"
                " (SELECT dish_id FROM swipe WHERE student_id = 1)"):
        client.post("/deck/swipe", data={"dish_id": str(d["dish_id"]), "verdict": "Pass"})


def test_seen_everything_offers_a_confirmed_reset_of_passes(client, db):
    choose_student(client, 1)
    swipe_everything(client, db)
    page = client.get("/deck").get_data(as_text=True)
    assert 'action="/deck/reset"' in page
    assert "confirm(" in page
    assert "Reset my Passes" in page


def test_reset_clears_passes_but_keeps_likes(client, db):
    choose_student(client, 1)
    swipe_everything(client, db)
    likes_before = db("SELECT dish_id FROM swipe WHERE student_id = 1 AND verdict = 'Like' ORDER BY dish_id")
    client.post("/deck/reset")
    assert not db("SELECT * FROM swipe WHERE student_id = 1 AND verdict = 'Pass'")
    assert db("SELECT dish_id FROM swipe WHERE student_id = 1 AND verdict = 'Like' ORDER BY dish_id") == likes_before
    assert "Fish Tacos" in client.get("/shortlist").get_data(as_text=True)


def test_reset_leaves_other_students_alone(client, db):
    choose_student(client, 1)
    others_before = db("SELECT * FROM swipe WHERE student_id <> 1 ORDER BY student_id, dish_id")
    client.post("/deck/reset")
    assert db("SELECT * FROM swipe WHERE student_id <> 1 ORDER BY student_id, dish_id") == others_before


def test_passed_dishes_come_back_but_liked_ones_do_not(client, db):
    choose_student(client, 1)
    swipe_everything(client, db)
    client.post("/deck/reset")
    liked = {r["dish_id"] for r in db("SELECT dish_id FROM swipe WHERE student_id = 1")}
    for _ in range(10):
        shown = shown_dish_id(client.get("/deck").get_data(as_text=True))
        assert shown is not None and shown not in liked


def test_reset_with_no_passes_says_so(client, db):
    choose_student(client, 1)
    client.post("/deck/reset")
    page = client.post("/deck/reset", follow_redirects=True).get_data(as_text=True)
    assert "no Passes to reset" in page


def test_reset_without_a_student_does_nothing(client, db):
    before = len(db("SELECT * FROM swipe"))
    client.post("/deck/reset")
    assert len(db("SELECT * FROM swipe")) == before
