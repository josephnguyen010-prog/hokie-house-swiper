def test_home_shows_app_name_and_catalog_counts(client):
    page = client.get("/").get_data(as_text=True)
    assert "Hokie Food Swiper" in page
    assert "8 Locations" in page
    assert "40 Dishes" in page
    assert "3 Students" in page


def test_northwind_demo_pages_are_gone(client):
    assert client.get("/products").status_code == 404
    assert client.get("/addsupplier").status_code == 404
