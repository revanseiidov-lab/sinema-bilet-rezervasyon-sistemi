"""Hafta 04 seans rotaları, koltuk durumu ve örnek veri testleri."""

import re

import pytest

from app import create_app
from db import get_db
FIRST_START = "2099-12-04T19:00:00"


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": tmp_path / "screenings.sqlite3"})


@pytest.fixture
def demo_app(app):
    result = app.test_cli_runner().invoke(args=["seed-demo", "--start-date", "2099-12-04"])
    assert result.exit_code == 0, result.exception
    return app


def test_demo_command_is_repeatable(demo_app):
    with demo_app.app_context():
        db = get_db()
        with db:
            db.execute("UPDATE bookings SET status = 'cancelled'")
    result = demo_app.test_cli_runner().invoke(args=["seed-demo", "--start-date", "2099-12-04"])
    assert result.exit_code == 0, result.exception
    with demo_app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM halls").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM seats").fetchone()[0] == 18
        assert db.execute("SELECT COUNT(*) FROM screenings").fetchone()[0] == 7
        assert [row["status"] for row in db.execute("SELECT status FROM bookings")] == [
            "cancelled",
        ]


def test_catalog_links_to_its_ordered_screenings(demo_app):
    client = demo_app.test_client()
    with demo_app.app_context():
        movie = get_db().execute(
            "SELECT id FROM movies WHERE title = ?", ("Kıyıdaki Fener",)
        ).fetchone()
    url = f'/filmler/{movie["id"]}/seanslar'
    assert f'href="{url}"' in client.get("/filmler").get_data(as_text=True)
    response = client.get(url)
    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert "Kıyıdaki Fener" in page
    assert "Örnek Salon · 150,00 TL" in page
    assert "175,50 TL" in page
    assert page.index("04.12.2099 19:00") < page.index("04.12.2099 21:00")
    assert "05.12.2099" not in page
    seat_links = re.findall(r'href="(/seanslar/\d+/koltuklar)"', page)
    assert len(seat_links) == 2
    assert client.get(seat_links[0]).status_code == 200


def test_film_without_a_screening_shows_empty_state(app):
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert result.exit_code == 0
    response = app.test_client().get("/filmler/1/seanslar")
    assert response.status_code == 200
    assert "henüz seans yok" in response.get_data(as_text=True)


def test_seat_status_depends_on_screening_and_active_booking(demo_app):
    with demo_app.app_context():
        db = get_db()
        first, second = db.execute(
            "SELECT id FROM screenings ORDER BY starts_at LIMIT 2"
        ).fetchall()
        assert db.execute(
            "SELECT starts_at FROM screenings WHERE id = ?", (first["id"],)
        ).fetchone()["starts_at"] == FIRST_START
    client = demo_app.test_client()
    first_url = f'/seanslar/{first["id"]}/koltuklar'
    second_url = f'/seanslar/{second["id"]}/koltuklar'
    first_page = client.get(first_url).get_data(as_text=True)
    second_page = client.get(second_url).get_data(as_text=True)
    assert first_page.count('class="seat available"') == 17
    assert re.search(r'seat occupied">\s*<strong>B3</strong>\s*<span>Dolu', first_page)
    assert second_page.count('class="seat available"') == 18

    with demo_app.app_context():
        db = get_db()
        with db:
            db.execute("UPDATE bookings SET status = 'cancelled'")
    page = client.get(first_url).get_data(as_text=True)
    assert page.count('class="seat available"') == 18


def test_screening_without_seats_shows_empty_state(app):
    assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        db = get_db()
        with db:
            db.execute("INSERT INTO halls (id, name) VALUES (1, 'Boş Salon')")
            db.execute("""
                INSERT INTO screenings (id, movie_id, hall_id, starts_at, price_kurus)
                VALUES (1, 1, 1, '2026-12-04T19:00:00', 15000)
            """)
    response = app.test_client().get("/seanslar/1/koltuklar")
    assert response.status_code == 200
    assert "henüz koltuk bilgisi yok" in response.get_data(as_text=True)


@pytest.mark.parametrize("path", [
    "/filmler/999/seanslar",
    "/seanslar/999/koltuklar",
    "/seanslar/gecersiz/koltuklar",
    "/seanslar/9223372036854775808/koltuklar",
])
def test_unknown_or_invalid_ids_return_turkish_404(demo_app, path):
    response = demo_app.test_client().get(path)
    assert response.status_code == 404
    assert "film veya seans bulunamadı" in response.get_data(as_text=True)


@pytest.mark.parametrize("path", ["/filmler/1/seanslar", "/seanslar/1/koltuklar"])
def test_read_errors_return_generic_503(app, path):
    response = app.test_client().get(path)
    page = response.get_data(as_text=True)
    assert response.status_code == 503
    assert "Hizmet Kullanılamıyor" in page
    assert "no such table" not in page
