def test_students_page_lists_every_student(client):
    page = client.get("/students").get_data(as_text=True)
    for name in ("Alex", "Jordan", "Sam"):
        assert name in page


def test_creating_a_student_with_a_valid_name_saves_it(client, db):
    resp = client.post("/students/new", data={"display_name": "  Taylor  "}, follow_redirects=True)
    assert "Taylor" in resp.get_data(as_text=True)
    assert db("SELECT * FROM student WHERE display_name = 'Taylor'")


def test_empty_name_is_rejected(client, db):
    page = client.post("/students/new", data={"display_name": "   "}).get_data(as_text=True)
    assert "Please enter a display name." in page
    assert len(db("SELECT * FROM student")) == 3


def test_name_over_50_characters_is_rejected_and_kept_in_form(client, db):
    long_name = "x" * 51
    page = client.post("/students/new", data={"display_name": long_name}).get_data(as_text=True)
    assert "50 characters or fewer" in page
    assert f'value="{long_name}"' in page
    assert len(db("SELECT * FROM student")) == 3


def test_name_of_exactly_50_characters_is_accepted(client, db):
    client.post("/students/new", data={"display_name": "y" * 50})
    assert db("SELECT * FROM student WHERE display_name = %s", ("y" * 50,))


def test_duplicate_name_is_rejected(client, db):
    page = client.post("/students/new", data={"display_name": "alex"}).get_data(as_text=True)
    assert "already taken" in page
    assert len(db("SELECT * FROM student")) == 3


def test_renaming_applies_validation(client, db):
    page = client.post("/students/1/edit", data={"display_name": "Jordan"}).get_data(as_text=True)
    assert "already taken" in page
    assert db("SELECT display_name FROM student WHERE student_id = 1")[0]["display_name"] == "Alex"


def test_renaming_to_own_name_and_to_a_new_name_works(client, db):
    client.post("/students/1/edit", data={"display_name": "Alex"})
    client.post("/students/1/edit", data={"display_name": "Alexandra"})
    assert db("SELECT display_name FROM student WHERE student_id = 1")[0]["display_name"] == "Alexandra"


def test_editing_a_missing_student_is_404(client):
    assert client.get("/students/999/edit").status_code == 404


def test_deleting_a_student_removes_their_swipes(client, db):
    assert db("SELECT * FROM swipe WHERE student_id = 1")
    client.post("/students/1/delete")
    assert not db("SELECT * FROM student WHERE student_id = 1")
    assert not db("SELECT * FROM swipe WHERE student_id = 1")
    assert db("SELECT * FROM swipe WHERE student_id = 2")
