import re

from conftest import choose_student


def test_every_plan_list_draws_each_plan(client, db):
    choose_student(client, 1)
    for url, n in (("/floor-plans", 30), ("/shortlist", 5), ("/match?with=2", 3), ("/complexes/4", 5)):
        page = client.get(url).get_data(as_text=True)
        assert page.count('<svg class="plan-drawing"') == n, url


def test_a_half_bath_is_drawn_as_a_half_bath(client, db):
    db("UPDATE floor_plan SET baths = 1.5 WHERE floor_plan_id = 10")
    page = client.get("/complexes/4").get_data(as_text=True)
    assert 'class="room bath half"' in page
