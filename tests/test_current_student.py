from conftest import choose_student


def test_every_page_shows_the_student_dropdown(client):
    for url in ("/", "/students"):
        page = client.get(url).get_data(as_text=True)
        assert 'name="student_id"' in page
        assert "Choose a Student" in page


def test_choosing_a_student_remembers_them_and_returns_to_the_page(client):
    resp = client.post("/current-student", data={"student_id": "2", "next": "/students"})
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/students")
    with client.session_transaction() as sess:
        assert sess["student_id"] == 2
    page = client.get("/").get_data(as_text=True)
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
