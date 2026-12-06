import re

from conftest import choose_student


def tab_bar(page):
    return re.search(r'<nav class="tab-bar".*?</nav>', page, re.S).group(0)


def test_tab_bar_has_four_destinations(client):
    bar = tab_bar(client.get("/").get_data(as_text=True))
    hrefs = re.findall(r'href="([^"]+)"', bar)
    assert hrefs == ["/deck", "/shortlist", "/match", "/more"]


def test_active_tab_is_marked(client):
    choose_student(client, 1)
    for path, active in (("/deck", "/deck"), ("/shortlist", "/shortlist"), ("/match", "/match"),
                         ("/complexes", "/more"), ("/floor-plans", "/more"), ("/students", "/more")):
        bar = tab_bar(client.get(path).get_data(as_text=True))
        marked = re.findall(r'href="([^"]+)"[^>]*aria-current="page"', bar)
        assert marked == [active], path


def test_more_lists_the_catalog_and_students(client):
    page = client.get("/more").get_data(as_text=True)
    for href in ('href="/complexes"', 'href="/floor-plans"', 'href="/students"'):
        assert href in page


def test_current_student_is_shown_in_the_shell_on_every_screen(client):
    for path in ("/", "/more", "/complexes", "/students"):
        assert 'class="who"' in client.get(path).get_data(as_text=True)
