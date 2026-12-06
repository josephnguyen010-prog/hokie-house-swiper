import html
import re

from conftest import choose_student


def listed_ids(page):
    return [int(i) for i in re.findall(r'data-plan-id="(\d+)"', page)]


def test_match_asks_for_a_student_when_there_are_none(client, db):
    db("DELETE FROM student")
    page = client.get("/match").get_data(as_text=True)
    assert "Who's swiping?" in html.unescape(page)


def roommates(page):
    return re.search(r'<ul class="roommates".*?</ul>', page, re.S).group(0)


def test_roommates_are_everyone_but_me_with_their_count_in_common(client):
    choose_student(client, 1)
    cards = roommates(client.get("/match?with=3").get_data(as_text=True))
    assert 'href="/match?with=2"' in cards and 'href="/match?with=3"' in cards and "with=1" not in cards
    assert re.search(r'with=2".*?3 in common', cards, re.S)
    assert re.search(r'with=3"[^>]*aria-current="page"', cards)


def test_with_no_roommate_chosen_it_opens_on_the_one_i_share_most_with(client):
    choose_student(client, 1)
    page = client.get("/match").get_data(as_text=True)
    assert listed_ids(page) == [12, 4, 17]          # Jordan: three in common; Sam: none
    assert "You &amp; Jordan" in page and re.search(r'pair-figure">3</span> places you both Liked', page)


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
    assert re.search(r'with=2"[^>]*aria-current="page"', page)


def test_a_like_and_a_pass_is_not_a_match(client):
    choose_student(client, 1)   # Alex Liked 4 and 17; Sam Passed them
    page = html.unescape(client.get("/match?with=3").get_data(as_text=True))
    assert listed_ids(page) == []
    assert "no Floor plans in common" in page and 'href="/deck"' in page


def test_matching_with_myself_is_refused(client):
    choose_student(client, 1)
    resp = client.get("/match?with=1", follow_redirects=True)
    page = html.unescape(resp.get_data(as_text=True))
    assert "Choose another Student" in page and "You & Alex" not in page


def test_unknown_or_invalid_student_is_ignored_or_404(client):
    choose_student(client, 1)
    assert client.get("/match?with=999").status_code == 404
    assert client.get("/match?with=abc").status_code == 200


def test_a_match_can_be_priciest_first(client):
    from conftest import choose_student
    import re
    choose_student(client, 1)
    cheap = [int(i) for i in re.findall(r'class="tile" data-plan-id="(\d+)"', client.get("/match?with=2").get_data(as_text=True))]
    dear = [int(i) for i in re.findall(r'class="tile" data-plan-id="(\d+)"', client.get("/match?with=2&sort=priciest").get_data(as_text=True))]
    assert dear == list(reversed(cheap)) and len(dear) == 3
