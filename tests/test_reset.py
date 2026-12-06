from conftest import choose_student
from test_deck import shown_dish_id


def swipe_everything(client, db):
    for d in db("SELECT dish_id FROM dish"):
        client.post("/deck/swipe", data={"dish_id": str(d["dish_id"]), "verdict": "Pass"})


def test_seen_everything_offers_a_confirmed_reset(client, db):
    choose_student(client, 1)
    swipe_everything(client, db)
    page = client.get("/deck").get_data(as_text=True)
    assert 'action="/deck/reset"' in page
    assert "confirm(" in page


def test_reset_clears_only_the_current_students_swipes(client, db):
    choose_student(client, 1)
    swipe_everything(client, db)
    others_before = len(db("SELECT * FROM swipe WHERE student_id <> 1"))
    resp = client.post("/deck/reset")
    assert resp.status_code == 302
    assert not db("SELECT * FROM swipe WHERE student_id = 1")
    assert len(db("SELECT * FROM swipe WHERE student_id <> 1")) == others_before


def test_deck_shows_dishes_again_after_reset(client, db):
    choose_student(client, 1)
    swipe_everything(client, db)
    client.post("/deck/reset")
    assert shown_dish_id(client.get("/deck").get_data(as_text=True)) is not None


def test_reset_without_a_student_does_nothing(client, db):
    before = len(db("SELECT * FROM swipe"))
    client.post("/deck/reset")
    assert len(db("SELECT * FROM swipe")) == before
