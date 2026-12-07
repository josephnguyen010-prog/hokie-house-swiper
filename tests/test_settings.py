import re
from conftest import choose_student


def theme_of(page):
    return re.search(r'<html[^>]*data-theme="(\w+)"', page).group(1)


def test_settings_is_in_the_menu_under_my_name(client):
    page = client.get("/").get_data(as_text=True)
    m = re.search(r'<details class="who-menu".*?</details>', page, re.S).group(0)
    assert 'href="/settings"' in m


def test_appearance_follows_the_system_until_chosen(client):
    page = client.get("/settings").get_data(as_text=True)
    assert theme_of(page) == "system"
    assert re.search(r'value="system"[^>]*checked', page)


def test_choosing_dark_is_remembered_on_every_screen(client):
    resp = client.post("/settings/appearance", data={"theme": "dark"})
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/settings")
    for url in ("/", "/deck", "/settings"):
        assert theme_of(client.get(url).get_data(as_text=True)) == "dark"
    assert re.search(r'value="dark"[^>]*checked', client.get("/settings").get_data(as_text=True))


def test_choosing_light_then_system(client):
    client.post("/settings/appearance", data={"theme": "light"})
    assert theme_of(client.get("/").get_data(as_text=True)) == "light"
    client.post("/settings/appearance", data={"theme": "system"})
    assert theme_of(client.get("/").get_data(as_text=True)) == "system"


def test_an_unknown_appearance_is_refused(client):
    client.post("/settings/appearance", data={"theme": "dark"})
    client.post("/settings/appearance", data={"theme": "purple"})
    page = client.get("/settings").get_data(as_text=True)
    assert theme_of(page) == "dark"
    assert "Choose Light, Dark or System." in page


def test_settings_offers_a_confirmed_reset_for_the_current_student(client):
    choose_student(client, 2)
    page = client.get("/settings").get_data(as_text=True)
    assert 'action="/settings/reset"' in page and "confirm(" in page
    assert "Reset my Likes and Passes" in page and "Jordan" in page


def test_reset_clears_likes_and_passes_for_the_current_student_only(client, db):
    choose_student(client, 1)
    assert db("SELECT * FROM swipe WHERE student_id = 1")
    others = db("SELECT * FROM swipe WHERE student_id <> 1 ORDER BY student_id, floor_plan_id")
    resp = client.post("/settings/reset")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/settings")
    assert not db("SELECT * FROM swipe WHERE student_id = 1")
    assert db("SELECT * FROM swipe WHERE student_id <> 1 ORDER BY student_id, floor_plan_id") == others
    assert "Every Floor plan is back in the deck." in client.get("/settings").get_data(as_text=True)


def test_reset_with_nothing_swiped_says_so(client):
    choose_student(client, 1)
    client.post("/settings/reset")
    page = client.post("/settings/reset", follow_redirects=True).get_data(as_text=True)
    assert "has no Likes or Passes to reset." in page
