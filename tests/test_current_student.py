import re

from conftest import choose_student


def test_first_visit_picks_a_student_automatically(client):
    page = client.get("/deck").get_data(as_text=True)
    assert "data-plan-id" in page and "Who's swiping?" not in page
    with client.session_transaction() as sess:
        assert sess["student_id"] == 1          # Alex, first by name


def test_top_bar_names_the_current_student_and_links_to_switching(client):
    page = client.get("/").get_data(as_text=True)
    bar = re.search(r'<header class="top-bar">.*?</header>', page, re.S).group(0)
    assert 'href="/students"' in bar and "Alex" in bar
    assert 'name="student_id"' not in bar


def test_switching_lives_under_settings_and_students(client):
    for url in ("/settings", "/students"):
        assert 'name="student_id"' in client.get(url).get_data(as_text=True)


def test_with_no_students_the_app_asks_for_one(client, db):
    db("DELETE FROM student")
    page = client.get("/deck").get_data(as_text=True)
    assert "Who's swiping?" in page and 'href="/students/new"' in page


def test_deleting_the_current_student_picks_another(client):
    choose_student(client, 1)
    client.post("/students/1/delete")
    client.get("/")
    with client.session_transaction() as sess:
        assert sess["student_id"] == 2          # Jordan is next by name


def test_choosing_a_student_remembers_them_and_returns_to_the_page(client):
    resp = client.post("/current-student", data={"student_id": "2", "next": "/students"})
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/students")
    with client.session_transaction() as sess:
        assert sess["student_id"] == 2
    page = client.get("/students").get_data(as_text=True)
    assert '<option value="2" selected>Jordan</option>' in page


def test_switching_to_another_student(client):
    choose_student(client, 1)
    client.post("/current-student", data={"student_id": "3", "next": "/"})
    with client.session_transaction() as sess:
        assert sess["student_id"] == 3


def test_choosing_a_student_that_does_not_exist_is_rejected(client):
    client.post("/current-student", data={"student_id": "999", "next": "/"})
    with client.session_transaction() as sess:
        assert "student_id" not in sess


def test_redirect_target_must_be_inside_the_app(client):
    resp = client.post("/current-student", data={"student_id": "1", "next": "https://evil.example"})
    assert resp.headers["Location"].endswith("/")
    assert "evil" not in resp.headers["Location"]


def test_deleting_the_current_student_clears_the_session(client):
    choose_student(client, 1)
    client.post("/students/1/delete")
    with client.session_transaction() as sess:
        assert "student_id" not in sess
