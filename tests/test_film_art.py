"""Ana sayfa, film afişleri ve eksik görsel davranışı."""

from app import create_app
from db import get_db
from film_art import POSTER_NAMES


def test_home_feature_and_catalog_serve_local_artwork(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "films.sqlite3"})
    assert app.test_cli_runner().invoke(args=["seed-demo"]).exit_code == 0
    client = app.test_client()

    home = client.get("/")
    assert home.status_code == 200
    markup = home.get_data(as_text=True)
    assert "Kıyıdaki Fener</h1>" in markup
    assert 'href="/filmler/1/seanslar">Seanslara Bak' in markup
    assert "Film Seçkisi" in markup
    assert client.get("/filmler/1/seanslar").status_code == 200
    hero = client.get("/static/posters/kiyidaki-fener-hero.webp")
    assert hero.status_code == 200
    assert hero.mimetype == "image/webp"

    catalog = client.get("/filmler").get_data(as_text=True)
    for poster in POSTER_NAMES.values():
        path = f"/static/posters/{poster}"
        assert path in catalog
        image = client.get(path)
        assert image.status_code == 200
        assert image.mimetype == "image/webp"


def test_movies_without_artwork_show_placeholder_and_keep_seance_link(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "films.sqlite3"})
    assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        db = get_db()
        with db:
            db.execute(
                """
                INSERT INTO movies (title, genre, duration_minutes, description, release_year)
                VALUES ('Yeni Film', 'Drama', 95, 'Afişi henüz yok.', 2026)
                """
            )
            movie_id = db.execute("SELECT id FROM movies WHERE title = 'Yeni Film'").fetchone()[0]

    client = app.test_client()
    page = client.get("/filmler").get_data(as_text=True)
    assert "Afiş yakında" in page
    assert "Yeni Film" in page
    assert f'href="/filmler/{movie_id}/seanslar"' in page
    assert client.get(f"/filmler/{movie_id}/seanslar").status_code == 200
