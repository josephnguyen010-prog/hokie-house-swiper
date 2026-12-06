import re

from conftest import choose_student


def shown_dish_id(page):
    match = re.search(r'data-dish-id="(\d+)"', page)
    return int(match.group(1)) if match else None


def swiped_ids(db, student_id):
    return {r["dish_id"] for r in db("SELECT dish_id FROM swipe WHERE student_id = %s", (student_id,))}


def test_deck_asks_for_a_student_when_none_is_chosen(client):
    page = client.get("/deck").get_data(as_text=True)
    assert "Who's swiping?" in page
    assert "data-dish-id" not in page


def test_deck_shows_one_unswiped_dish_with_its_details(client, db):
    choose_student(client, 1)
    page = client.get("/deck").get_data(as_text=True)
    dish_id = shown_dish_id(page)
    assert dish_id is not None
    assert dish_id not in swiped_ids(db, 1)
    dish = db("SELECT d.name, l.name AS loc, l.area FROM dish d JOIN location l USING (location_id)"
              " WHERE dish_id = %s", (dish_id,))[0]
    assert dish["name"] in page and dish["area"] in page
    assert ">Like<" in page and ">Pass<" in page


def test_already_swiped_dishes_never_appear(client, db):
    choose_student(client, 1)
    swiped = swiped_ids(db, 1)
    for _ in range(15):
        assert shown_dish_id(client.get("/deck").get_data(as_text=True)) not in swiped


def test_like_records_a_swipe_and_returns_to_the_deck(client, db):
    choose_student(client, 1)
    resp = client.post("/deck/swipe", data={"dish_id": "10", "verdict": "Like"})
    assert resp.status_code == 302 and "/deck" in resp.headers["Location"]
    assert db("SELECT verdict FROM swipe WHERE student_id = 1 AND dish_id = 10")[0]["verdict"] == "Like"


def test_pass_records_a_swipe(client, db):
    choose_student(client, 1)
    client.post("/deck/swipe", data={"dish_id": "10", "verdict": "Pass"})
    assert db("SELECT verdict FROM swipe WHERE student_id = 1 AND dish_id = 10")[0]["verdict"] == "Pass"


def test_second_swipe_on_the_same_dish_updates_the_first(client, db):
    choose_student(client, 1)
    client.post("/deck/swipe", data={"dish_id": "6", "verdict": "Like"})  # Alex had passed on 6
    rows = db("SELECT verdict FROM swipe WHERE student_id = 1 AND dish_id = 6")
    assert [r["verdict"] for r in rows] == ["Like"]


def test_invalid_swipes_are_refused(client, db):
    choose_student(client, 1)
    before = len(db("SELECT * FROM swipe"))
    assert client.post("/deck/swipe", data={"dish_id": "10", "verdict": "Love"}).status_code == 400
    assert client.post("/deck/swipe", data={"dish_id": "999", "verdict": "Like"}).status_code == 404
    assert len(db("SELECT * FROM swipe")) == before


def test_swiping_without_a_student_records_nothing(client, db):
    before = len(db("SELECT * FROM swipe"))
    client.post("/deck/swipe", data={"dish_id": "10", "verdict": "Like"})
    assert len(db("SELECT * FROM swipe")) == before


def test_deck_says_seen_everything_when_every_dish_is_swiped(client, db):
    choose_student(client, 1)
    for d in db("SELECT dish_id FROM dish"):
        client.post("/deck/swipe", data={"dish_id": str(d["dish_id"]), "verdict": "Pass"})
    page = client.get("/deck").get_data(as_text=True)
    assert "You've seen everything" in page
    assert shown_dish_id(page) is None
