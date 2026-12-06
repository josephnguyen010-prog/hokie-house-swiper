"""Delete buttons build a JavaScript confirm() message from user-entered names.
A quote in a name must not break out of that script."""
import re


def confirm_handlers(page):
    return re.findall(r"onsubmit='return confirm\(([^']*)\);'", page)


def test_names_with_quotes_cannot_break_the_confirm_script(client):
    client.post("/students/new", data={"display_name": "O'Brien\"); alert(1); //"})
    page = client.get("/students").get_data(as_text=True)
    handlers = confirm_handlers(page)
    assert len(handlers) == 4                      # one per Student, all well-formed
    assert not any("'" in h for h in handlers)


def test_location_with_apostrophe_still_asks_for_confirmation(client):
    page = client.get("/locations/5").get_data(as_text=True)   # Benny Marzano's
    assert len(confirm_handlers(page)) == 1


def test_dish_delete_buttons_ask_for_confirmation(client):
    page = client.get("/dishes").get_data(as_text=True)
    assert len(confirm_handlers(page)) == 40
