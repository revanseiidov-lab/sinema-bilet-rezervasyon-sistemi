"""Koltuk seçimi ve rezervasyon formu doğrulaması."""

import re

import pytest

from app import create_app
from db import get_db


@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "reservation.sqlite3"})
    result = app.test_cli_runner().invoke(args=["seed-demo"])
    assert result.exit_code == 0, result.exception
    return app


def test_available_seat_link_opens_and_submits_form_without_booking(app):
    client = app.test_client()
    page = client.get("/seanslar/1/koltuklar").get_data(as_text=True)
    links = re.findall(r'href="(/seanslar/1/rezervasyon\?seat_id=\d+)"', page)
    assert len(links) == 17
    url = links[0]
    response = client.get(url)
    assert response.status_code == 200
    assert "Seçilen koltuk <strong>A1</strong>" in response.get_data(as_text=True)
    seat_id = url.split("=")[1]
    submitted = client.post("/seanslar/1/rezervasyon", data={"seat_id": seat_id})
    assert submitted.status_code == 200
    assert "Koltuk seçiminiz doğrulandı" in submitted.get_data(as_text=True)
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 1


@pytest.mark.parametrize("data", [{}, {"seat_id": "geçersiz"}, {"seat_id": "9999"}])
def test_form_rejects_missing_invalid_and_unknown_seat(app, data):
    response = app.test_client().post("/seanslar/1/rezervasyon", data=data)
    assert response.status_code == 400
    assert "geçerli bir koltuk seçin" in response.get_data(as_text=True)


def test_form_rejects_occupied_seat_on_get_and_post(app):
    client = app.test_client()
    with app.app_context():
        seat_id = get_db().execute("SELECT seat_id FROM bookings").fetchone()[0]
    responses = (
        client.get(f"/seanslar/1/rezervasyon?seat_id={seat_id}"),
        client.post("/seanslar/1/rezervasyon", data={"seat_id": seat_id}),
    )
    for response in responses:
        assert response.status_code == 409
        assert "Bu koltuk dolu" in response.get_data(as_text=True)


def test_form_rejects_seat_from_another_hall(app):
    with app.app_context():
        db = get_db()
        with db:
            hall = db.execute("INSERT INTO halls (name) VALUES ('Başka Salon')")
            seat = db.execute(
                "INSERT INTO seats (hall_id, row_label, seat_number) VALUES (?, 'A', 1)",
                (hall.lastrowid,),
            )
    response = app.test_client().post(
        "/seanslar/1/rezervasyon", data={"seat_id": seat.lastrowid}
    )
    assert response.status_code == 400
    assert "geçerli bir koltuk seçin" in response.get_data(as_text=True)


def test_form_unknown_screening_returns_turkish_404(app):
    response = app.test_client().get("/seanslar/999/rezervasyon?seat_id=1")
    assert response.status_code == 404
    assert "Sayfa Bulunamadı" in response.get_data(as_text=True)
