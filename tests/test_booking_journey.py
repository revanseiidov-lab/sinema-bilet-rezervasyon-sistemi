"""Katalogdan rezervasyon onayına kadar HTTP regresyonu."""

import re

from app import create_app
from db import get_db


def test_customer_journey_and_conflict_recovery(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "journey.sqlite3"})
    assert app.test_cli_runner().invoke(args=["seed-demo"]).exit_code == 0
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
        r'href="(/seanslar/\d+/koltuklar)">Koltukları Gör<span[^>]*>: 04.12.2026 19:00',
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

    first_action, first_fields = read_form(first, seat_urls[0])
    second_action, second_fields = read_form(second, seat_urls[0])
    first_booking = first.post(first_action, data=first_fields)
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
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 3
