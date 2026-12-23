"""Katalogdan rezervasyon onayına kadar HTTP regresyonu."""

import re

from app import create_app
from db import get_db
from test_auth import submit_credentials, token_for


def test_customer_journey_and_conflict_recovery(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "journey.sqlite3"})
    assert app.test_cli_runner().invoke(args=["seed-demo", "--start-date", "2099-12-04"]).exit_code == 0
    first = app.test_client()
    second = app.test_client()

    home = first.get("/")
    catalog_path = re.search(r'href="(/filmler)"', home.get_data(as_text=True))[1]
    catalog = first.get(catalog_path)
    screenings_path = re.search(
        r'href="(/filmler/\d+/seanslar)">Seansları Gör<span[^>]*>: Kıyıdaki Fener',
        catalog.get_data(as_text=True),
    )[1]
    screenings = first.get(screenings_path)
    seat_map_path = re.search(
        r'href="(/seanslar/\d+/koltuklar)">Koltukları Gör<span[^>]*>: 04.12.2099 19:00',
        screenings.get_data(as_text=True),
    )[1]
    seat_map = first.get(seat_map_path)
    assert all(page.status_code == 200 for page in (home, catalog, screenings, seat_map))
    seat_urls = re.findall(
        r'href="(/seanslar/\d+/rezervasyon\?seat_id=\d+)"', seat_map.get_data(as_text=True)
    )

    def read_form(client, path):
        page = client.get(path)
        assert page.status_code == 200
        markup = page.get_data(as_text=True)
        action = re.search(r'<form method="post" action="([^"]+)"', markup)[1]
        fields = dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]+)"', markup))
        return action, fields

    assert first.get(seat_urls[0]).headers["Location"] == "/giris"
    assert first.post("/seanslar/1/rezervasyon", data={"seat_id": 1}).status_code == 303
    for client, username in ((first, "Ilk_Izleyici"), (second, "Ikinci_Izleyici")):
        assert submit_credentials(client, "/kayit", username).status_code == 303
        login = submit_credentials(client, "/giris", username)
        expected = seat_urls[0] if client is first else "/hesabim"
        assert login.headers["Location"] == expected
        assert "Henüz bir rezervasyonunuz yok." in client.get("/rezervasyonlarim").get_data(as_text=True)

    first_action, first_fields = read_form(first, seat_urls[0])
    second_action, second_fields = read_form(second, seat_urls[0])
    first_booking = first.post(first_action, data={**first_fields, "user_id": "2"})
    assert first_booking.status_code == 303
    first_url = first_booking.headers["Location"]
    for _ in range(2):
        confirmation = first.get(first_url)
        assert confirmation.status_code == 200
        assert "Koltuk <strong>A1</strong>" in confirmation.get_data(as_text=True)

    conflict = second.post(second_action, data=second_fields)
    assert conflict.status_code == 409
    conflict_markup = conflict.get_data(as_text=True)
    assert f'href="{seat_map_path}">Koltuk Planına Dön' in conflict_markup
    expired = second.post(second_action, data={"seat_id": second_fields["seat_id"]})
    assert expired.status_code == 400
    assert f'href="{seat_map_path}">Koltuk Planına Dön' in expired.get_data(as_text=True)

    retry_action, retry_fields = read_form(second, seat_urls[1])
    retry = second.post(retry_action, data=retry_fields)
    assert retry.status_code == 303
    retry_url = retry.headers["Location"]
    assert retry_url != first_url
    assert "Koltuk <strong>A2</strong>" in second.get(retry_url).get_data(as_text=True)
    assert second.get(first_url).status_code == 404
    assert app.test_client().get(first_url).status_code == 404
    assert first.get(retry_url).status_code == 404
    personal_page = first.get("/rezervasyonlarim")
    assert personal_page.headers["Cache-Control"] == "no-store"
    markup = personal_page.get_data(as_text=True)
    assert first_url in markup and retry_url not in markup
    cancellation = re.search(r'action="(/rezervasyonlar/\d+/iptal)"', markup)[1]
    assert first.get(cancellation).status_code == 405
    assert first.post(cancellation).status_code == 400

    second_token = token_for(second, "/rezervasyonlarim")
    denied = second.post(cancellation, data={"csrf_token": second_token}, follow_redirects=True)
    assert "Bu rezervasyon iptal edilemiyor." in denied.get_data(as_text=True)
    assert "Dolu" in first.get(seat_map_path).get_data(as_text=True)

    first_token = token_for(first, "/rezervasyonlarim")
    result = first.post(cancellation, data={"csrf_token": first_token}, follow_redirects=True)
    assert "Rezervasyon iptal edildi." in result.get_data(as_text=True)
    assert "İptal edildi" in result.get_data(as_text=True)
    assert "Rezervasyon İptal Edildi" in first.get(first_url).get_data(as_text=True)
    repeated = first.post(cancellation, data={"csrf_token": first_token}, follow_redirects=True)
    assert "Bu rezervasyon iptal edilemiyor." in repeated.get_data(as_text=True)
    reopened_action, reopened_fields = read_form(second, seat_urls[0])
    new_booking = second.post(reopened_action, data=reopened_fields)
    assert new_booking.status_code == 303
    assert new_booking.headers["Location"] != first_url
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 4
        with db:
            db.execute("UPDATE screenings SET starts_at = '2000-01-01T01:00:00' WHERE id = 1")
        booking_id = db.execute(
            "SELECT id FROM bookings WHERE confirmation_code = ?",
            (new_booking.headers["Location"].rsplit("/", 1)[-1],),
        ).fetchone()[0]
    expired_cancel = second.post(
        f"/rezervasyonlar/{booking_id}/iptal", data={"csrf_token": second_token},
        follow_redirects=True,
    )
    assert "Bu rezervasyon iptal edilemiyor." in expired_cancel.get_data(as_text=True)
    assert second.get(seat_urls[0]).status_code == 409


def test_booking_owner_migration_preserves_old_records(tmp_path):
    from pathlib import Path

    schema = Path(__file__).resolve().parents[1] / "schema.sql"
    legacy_schema = schema.read_text(encoding="utf-8").replace(
        "    user_id INTEGER REFERENCES users(id),\n", ""
    )
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "legacy.sqlite3"})
    with app.app_context():
        db = get_db()
        db.executescript(legacy_schema)
        db.executescript("""
            INSERT INTO movies VALUES (100, 'Eski Film', 'Drama', 90, 'Özet', 2020);
            INSERT INTO halls VALUES (100, 'Eski Salon');
            INSERT INTO seats VALUES (100, 100, 'A', 1);
            INSERT INTO screenings VALUES (100, 100, 100, '2099-12-01T19:00:00', 10000);
            INSERT INTO bookings (screening_id, seat_id, hall_id, confirmation_code)
            VALUES (100, 100, 100, 'ESKI-KOD');
        """)
    for _ in range(2):
        assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        db = get_db()
        old = db.execute("SELECT user_id, status FROM bookings WHERE id = 1").fetchone()
        assert tuple(old) == (None, "active")
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    assert app.test_client().get("/rezervasyonlar/ESKI-KOD").status_code == 200
