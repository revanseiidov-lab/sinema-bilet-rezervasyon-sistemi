"""Katalog araması, tür filtresi ve film ayrıntısı."""

import pytest

from app import create_app
from db import get_db


@pytest.fixture
def demo_app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "catalog.sqlite3"})
    assert app.test_cli_runner().invoke(args=["seed-demo"]).exit_code == 0
    return app


def test_title_search_handles_turkish_case_and_diacritics(demo_app):
    client = demo_app.test_client()
    for query in ("KÂĞITTAN", "KAGITTAN", "  kâğıttan  "):
        response = client.get("/filmler", query_string={"q": query})
        assert response.status_code == 200
        markup = response.get_data(as_text=True)
        assert "Kâğıttan Kanatlar" in markup
        assert "Mavi Yörünge" not in markup


def test_title_and_genre_filters_apply_together_and_can_be_cleared(demo_app):
    client = demo_app.test_client()
    filtered = client.get("/filmler", query_string={"q": "fener", "genre": "Drama"})
    page = filtered.get_data(as_text=True)
    assert "Kıyıdaki Fener" in page
    assert "Son Tren" not in page
    assert 'value="Drama" selected' in page
    assert 'value="fener"' in page

    unmatched = client.get("/filmler", query_string={"q": "fener", "genre": "Gerilim"})
    page = unmatched.get_data(as_text=True)
    assert unmatched.status_code == 200
    assert "Sonuç bulunamadı." in page
    assert "Kıyıdaki Fener" not in page
    assert 'href="/filmler">Filtreleri Temizle' in page
    assert "Son Tren" in client.get("/filmler").get_data(as_text=True)


def test_genre_can_be_selected_without_a_title(demo_app):
    response = demo_app.test_client().get("/filmler", query_string={"genre": "Bilim Kurgu"})
    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert "Mavi Yörünge" in page
    assert "Kıyıdaki Fener" not in page
    assert 'value="Bilim Kurgu" selected' in page


def test_movie_detail_shows_metadata_poster_and_same_movie_screenings(demo_app):
    client = demo_app.test_client()
    catalog = client.get("/filmler").get_data(as_text=True)
    assert 'href="/filmler/1">Kıyıdaki Fener' in catalog
    detail = client.get("/filmler/1")
    assert detail.status_code == 200
    page = detail.get_data(as_text=True)
    assert "Kıyıdaki Fener</h1>" in page
    assert "/static/posters/kiyidaki-fener.webp" in page
    assert "Bir balıkçı, yıllar sonra kasabasına döner." in page
    assert all(text in page for text in ("Drama", "96 dk", "2021"))
    assert 'href="/filmler/1/seanslar">Seanslara Bak' in page
    assert client.get("/filmler/1/seanslar").status_code == 200


def test_movie_detail_unknown_id_and_missing_poster(demo_app):
    with demo_app.app_context():
        db = get_db()
        with db:
            movie_id = db.execute("""
                INSERT INTO movies (title, genre, duration_minutes, description, release_year)
                VALUES ('Afişsiz Film', 'Drama', 90, 'Afiş bekleniyor.', 2026)
            """).lastrowid
    client = demo_app.test_client()
    detail = client.get(f"/filmler/{movie_id}")
    assert detail.status_code == 200
    assert "Afiş yakında" in detail.get_data(as_text=True)
    assert client.get("/filmler/9999").status_code == 404
