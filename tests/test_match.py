import html
import re

from conftest import choose_student


def listed_ids(page):
    return [int(i) for i in re.findall(r'data-plan-id="(\d+)"', page)]


def test_match_asks_for_a_student_when_there_are_none(client, db):
    db("DELETE FROM student")
    page = client.get("/match").get_data(as_text=True)
    assert "Who's swiping?" in html.unescape(page)


def test_picker_lists_everyone_but_me(client):
    choose_student(client, 1)
    page = client.get("/match").get_data(as_text=True)
    picker = re.search(r'<select[^>]*name="with".*?</select>', page, re.S).group(0)
    assert 'value="2"' in picker and 'value="3"' in picker and 'value="1"' not in picker


def test_common_likes_only_cheapest_first(client):
    choose_student(client, 1)
    assert listed_ids(client.get("/match?with=2").get_data(as_text=True)) == [12, 4, 17]
    choose_student(client, 2)
    assert listed_ids(client.get("/match?with=3").get_data(as_text=True)) == [22]


def test_each_match_shows_its_details(client):
    choose_student(client, 1)
    page = html.unescape(client.get("/match?with=2").get_data(as_text=True))
    for text in ("Foxridge", "750 Hethwood Blvd", "Bus route", "3 bed", "2 bath", "$560"):
        assert text in page
    assert '<option value="2" selected' in page


def test_a_like_and_a_pass_is_not_a_match(client):
    choose_student(client, 1)   # Alex Liked 4 and 17; Sam Passed them
    page = html.unescape(client.get("/match?with=3").get_data(as_text=True))
    assert listed_ids(page) == []
    assert "no Floor plans in common" in page and 'href="/deck"' in page


def test_matching_with_myself_is_refused(client):
    choose_student(client, 1)
    resp = client.get("/match?with=1", follow_redirects=True)
    page = html.unescape(resp.get_data(as_text=True))
    assert "Choose another Student" in page and listed_ids(page) == []


def test_unknown_or_invalid_student_is_ignored_or_404(client):
    choose_student(client, 1)
    assert client.get("/match?with=999").status_code == 404
    assert client.get("/match?with=abc").status_code == 200
