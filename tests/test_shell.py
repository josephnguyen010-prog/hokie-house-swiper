import re

from conftest import choose_student


def tab_bar(page):
    return re.search(r'<nav class="tab-bar".*?</nav>', page, re.S).group(0)


def menu(page):
    return re.search(r'<details class="who-menu".*?</details>', page, re.S).group(0)


def test_tab_bar_order_is_likes_deck_match_map(client):
    bar = tab_bar(client.get("/").get_data(as_text=True))
    assert re.findall(r'href="([^"]+)"', bar) == ["/likes", "/deck", "/match", "/map"]
    assert 'class="tab-deck"' in bar


def test_top_bar_has_the_same_four(client):
    page = client.get("/").get_data(as_text=True)
    top = re.search(r'<nav class="top-nav".*?</nav>', page, re.S).group(0)
    assert re.findall(r'href="([^"]+)"', top) == ["/likes", "/deck", "/match", "/map"]


def test_active_tab_is_marked(client):
    choose_student(client, 1)
    for path, active in (("/deck", ["/deck"]), ("/likes", ["/likes"]), ("/match", ["/match"]), ("/map", ["/map"]),
                         ("/complexes", []), ("/settings", [])):
        bar = tab_bar(client.get(path).get_data(as_text=True))
        assert re.findall(r'href="([^"]+)"[^>]*aria-current="page"', bar) == active, path


def test_the_menu_under_my_name_holds_the_rest(client):
    m = menu(client.get("/deck").get_data(as_text=True))
    assert "Alex" in m
    for href in ("/complexes", "/floor-plans", "/students", "/settings"):
        assert f'href="{href}"' in m


def test_the_menu_is_on_every_screen(client):
    for path in ("/", "/likes", "/complexes", "/students", "/settings"):
        assert '<details class="who-menu"' in client.get(path).get_data(as_text=True)


def test_more_is_gone(client):
    assert client.get("/more").status_code == 404
