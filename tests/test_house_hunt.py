import re

from conftest import choose_student


def tile_ids(page):
    return [int(i) for i in re.findall(r'class="tile" data-plan-id="(\d+)"', page)]


def tile(page, plan_id):
    start = page.index(f'data-plan-id="{plan_id}"')
    return page[start:page.index("</li>", start)]


def members_section(page):
    start = page.index('class="card members"')
    return page[start:page.index("</section>", start)]


def plan(db, plan_id):
    return db("SELECT beds, rent FROM floor_plan WHERE floor_plan_id = %s", (plan_id,))[0]


# ---------------------------------------------------------------- The group page

def test_the_group_page_shows_the_hunt_and_everyone_in_it(client):
    choose_student(client, 1)
    page = client.get("/group").get_data(as_text=True)
    assert "The Hokie house" in page
    assert "3 people · looking for 3+ bedrooms" in page
    for name in ("Alex", "Jordan", "Sam"):
        assert name in members_section(page)


def test_budgets_stay_private(client):
    choose_student(client, 1)
    page = client.get("/group").get_data(as_text=True)
    members = members_section(page)
    assert "650" not in members and "700" not in members
    assert members.count("Budget set") == 2 and "No budget yet" in members
    assert 'value="700"' in page        # my own budget, in my own form
    assert 'value="650"' not in page    # never Jordan's


def test_each_place_shows_where_the_group_stands(client):
    choose_student(client, 1)
    page = client.get("/group").get_data(as_text=True)
    assert "Waiting on Sam" in tile(page, 12)     # Alex and Jordan Liked, Sam hasn't swiped
    assert "Sam passed" in tile(page, 4)          # Alex and Jordan Liked, Sam passed
    assert "Alex passed" in tile(page, 22)        # Jordan and Sam Liked, Alex passed
    assert "2 of 3 Liked" in tile(page, 12)


def test_a_place_everyone_liked_comes_first(client):
    choose_student(client, 3)
    client.post("/deck/swipe", data={"floor_plan_id": "12", "verdict": "Like"})
    page = client.get("/group").get_data(as_text=True)
    assert tile_ids(page)[0] == 12
    assert "Everyone Liked" in tile(page, 12)


def test_more_likes_rank_higher_than_fewer(client, db):
    choose_student(client, 1)
    order = tile_ids(client.get("/group").get_data(as_text=True))
    likes = {r["floor_plan_id"]: r["n"] for r in db("SELECT floor_plan_id, SUM(verdict = 'Like') AS n FROM swipe GROUP BY floor_plan_id")}
    counts = [likes[i] for i in order]
    assert counts == sorted(counts, reverse=True)
    assert order.index(4) < order.index(14)    # 2 Likes and a Pass beats 1 Like


def test_only_places_someone_in_the_group_liked_are_listed(client, db):
    choose_student(client, 1)
    shown = set(tile_ids(client.get("/group").get_data(as_text=True)))
    liked = {r["floor_plan_id"] for r in db("SELECT DISTINCT floor_plan_id FROM swipe WHERE verdict = 'Like'")}
    assert shown == liked


def test_a_holdout_gets_a_gentle_nudge(client):
    choose_student(client, 1)
    page = client.get("/group").get_data(as_text=True)
    assert "Sam passed on 2 places everyone else Liked." in page


def test_the_group_page_is_part_of_match(client):
    choose_student(client, 1)
    page = client.get("/group").get_data(as_text=True)
    assert re.search(r'<a href="/match"[^>]*aria-current="page"', page)    # Match tab lit
    assert re.search(r'<a href="/group" aria-current="page">House hunt</a>', page)
    assert '<a href="/group">House hunt</a>' in client.get("/match").get_data(as_text=True)


# ---------------------------------------------------------------- Budget

def test_setting_and_clearing_my_budget(client, db):
    choose_student(client, 3)
    client.post("/group/budget", data={"max_rent": "600"})
    assert db("SELECT max_rent FROM hunt_member WHERE student_id = 3")[0]["max_rent"] == 600
    client.post("/group/budget", data={"max_rent": ""})
    assert db("SELECT max_rent FROM hunt_member WHERE student_id = 3")[0]["max_rent"] is None


def test_a_bad_budget_is_refused(client, db):
    choose_student(client, 3)
    page = client.post("/group/budget", data={"max_rent": "lots"}, follow_redirects=True).get_data(as_text=True)
    assert "Enter your budget in whole dollars" in page
    assert db("SELECT max_rent FROM hunt_member WHERE student_id = 3")[0]["max_rent"] is None


# ---------------------------------------------------------------- The group deck

def test_the_group_deck_fits_everyone(client, db):
    choose_student(client, 1)
    for _ in range(12):
        page = client.get("/deck?group=1").get_data(as_text=True)
        pid = int(re.search(r'class="plan-card" data-plan-id="(\d+)"', page).group(1))
        p = plan(db, pid)
        assert p["beds"] >= 3 and p["rent"] <= 650     # Jordan's 650 is the lowest budget


def test_the_group_deck_offers_one_bedroom_each_first(client, db):
    choose_student(client, 1)
    for _ in range(5):
        page = client.get("/deck?group=1").get_data(as_text=True)
        pid = int(re.search(r'class="plan-card" data-plan-id="(\d+)"', page).group(1))
        assert plan(db, pid)["beds"] == 3


def test_the_group_filter_is_offered_and_labelled(client):
    choose_student(client, 1)
    page = client.get("/deck").get_data(as_text=True)
    assert 'id="f-group"' in page and "Fits The Hokie house" in page
    page = client.get("/deck?group=1").get_data(as_text=True)
    assert "<summary>Filters · fits The Hokie house</summary>" in page
    assert '<input type="hidden" name="group" value="1">' in page


def test_swiping_keeps_the_group_filter(client):
    choose_student(client, 1)
    page = client.get("/deck?group=1").get_data(as_text=True)
    pid = re.search(r'class="plan-card" data-plan-id="(\d+)"', page).group(1)
    response = client.post("/deck/swipe", data={"floor_plan_id": pid, "verdict": "Pass", "group": "1"})
    assert "group=1" in response.headers["Location"]


def test_without_a_group_there_is_no_group_filter(client, db):
    db("DELETE FROM hunt_member")
    choose_student(client, 1)
    page = client.get("/deck?group=1").get_data(as_text=True)
    assert 'id="f-group"' not in page and "Filters ·" not in page


# ---------------------------------------------------------------- Starting, joining and leaving

def test_starting_a_hunt(client, db):
    db("DELETE FROM house_hunt")
    choose_student(client, 1)
    page = client.get("/group").get_data(as_text=True)
    assert "Start a House hunt" in page
    page = client.post("/group", data={"name": "Toms Creek crew", "member": ["2"]},
                       follow_redirects=True).get_data(as_text=True)
    assert "Toms Creek crew" in page and "2 people" in page
    assert {r["student_id"] for r in db("SELECT student_id FROM hunt_member")} == {1, 2}


def test_a_hunt_needs_a_name(client, db):
    db("DELETE FROM house_hunt")
    choose_student(client, 1)
    page = client.post("/group", data={"name": "  "}, follow_redirects=True).get_data(as_text=True)
    assert "Please give your House hunt a name." in page
    assert db("SELECT COUNT(*) AS n FROM house_hunt")[0]["n"] == 0


def test_you_cannot_add_someone_already_in_another_hunt(client, db):
    db("DELETE FROM hunt_member WHERE student_id = 1")
    choose_student(client, 1)
    page = client.post("/group", data={"name": "Mine", "member": ["2"]}, follow_redirects=True).get_data(as_text=True)
    assert "Jordan is already in another House hunt." in page
    assert db("SELECT hunt_id FROM hunt_member WHERE student_id = 2")[0]["hunt_id"] == 1


def test_adding_a_roommate_later(client, db):
    db("DELETE FROM hunt_member WHERE student_id = 3")
    choose_student(client, 1)
    assert "Sam" in client.get("/group").get_data(as_text=True).split('id="h-add"')[1]
    client.post("/group/add", data={"student_id": "3"})
    assert db("SELECT hunt_id FROM hunt_member WHERE student_id = 3")[0]["hunt_id"] == 1


def test_leaving_keeps_the_hunt_for_the_others(client, db):
    choose_student(client, 3)
    client.post("/group/leave")
    assert {r["student_id"] for r in db("SELECT student_id FROM hunt_member")} == {1, 2}
    assert "Start a House hunt" in client.get("/group").get_data(as_text=True)


def test_the_last_one_out_closes_the_hunt(client, db):
    for sid in (1, 2, 3):
        choose_student(client, sid)
        client.post("/group/leave")
    assert db("SELECT COUNT(*) AS n FROM house_hunt")[0]["n"] == 0


def test_removing_another_member(client, db):
    choose_student(client, 1)
    page = client.post("/group/remove", data={"student_id": "3"}, follow_redirects=True).get_data(as_text=True)
    assert "Removed Sam from The Hokie house." in page
    assert {r["student_id"] for r in db("SELECT student_id FROM hunt_member")} == {1, 2}
    assert db("SELECT COUNT(*) AS n FROM swipe WHERE student_id = 3")[0]["n"] > 0


def test_each_other_member_has_a_remove_button_but_not_me(client):
    choose_student(client, 1)
    members = members_section(client.get("/group").get_data(as_text=True))
    assert 'aria-label="Remove Jordan"' in members and 'aria-label="Remove Sam"' in members
    assert 'aria-label="Remove Alex"' not in members


def test_you_cannot_remove_yourself_or_an_outsider(client, db):
    db("DELETE FROM hunt_member WHERE student_id = 3")
    choose_student(client, 1)
    for sid in ("1", "3"):
        page = client.post("/group/remove", data={"student_id": sid}, follow_redirects=True).get_data(as_text=True)
        assert "Please choose someone else in your House hunt." in page
    assert {r["student_id"] for r in db("SELECT student_id FROM hunt_member")} == {1, 2}


def test_deleting_the_hunt_for_everyone(client, db):
    choose_student(client, 2)
    page = client.post("/group/delete", follow_redirects=True).get_data(as_text=True)
    assert "Deleted The Hokie house." in page
    assert db("SELECT COUNT(*) AS n FROM house_hunt")[0]["n"] == 0
    assert db("SELECT COUNT(*) AS n FROM hunt_member")[0]["n"] == 0
    assert db("SELECT COUNT(*) AS n FROM swipe WHERE verdict = 'Like'")[0]["n"] > 0


def test_without_a_hunt_there_is_nothing_to_delete(client, db):
    db("DELETE FROM house_hunt")
    choose_student(client, 1)
    assert client.post("/group/delete").status_code == 404
    assert client.post("/group/remove", data={"student_id": "2"}).status_code == 404


def test_deleting_a_student_takes_them_out_of_the_hunt(client, db):
    db("DELETE FROM student WHERE student_id = 3")
    assert {r["student_id"] for r in db("SELECT student_id FROM hunt_member")} == {1, 2}
