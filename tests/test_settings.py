import re


def theme_of(page):
    return re.search(r'<html[^>]*data-theme="(\w+)"', page).group(1)


def test_settings_is_reached_from_more_and_counts_as_more(client):
    more = client.get("/more").get_data(as_text=True)
    assert 'href="/settings"' in more
    page = client.get("/settings").get_data(as_text=True)
    tabs = re.search(r'<nav class="tab-bar".*?</nav>', page, re.S).group(0)
    assert re.search(r'href="/more" aria-current="page"', tabs)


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
