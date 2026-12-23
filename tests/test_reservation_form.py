"""Koltuk seçimi ve rezervasyon formu doğrulaması."""

import re
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

import app as cinema_app
import db as database
from app import create_app
from db import get_db


@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "reservation.sqlite3"})
    result = app.test_cli_runner().invoke(args=["seed-demo"])
    assert result.exit_code == 0, result.exception
    with app.app_context():
        db = get_db()
        with db:
            db.execute("INSERT INTO users (username, username_key, password_hash) VALUES ('Test', 'test', 'fixture')")
    return app


def signed_in_client(app):
    client = app.test_client()
    with client.session_transaction() as session:
        session["user_id"] = 1
    return client


def form_token(client, seat_id=1):
    page = client.get(f"/seanslar/1/rezervasyon?seat_id={seat_id}").get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', page)[1]


def test_available_seat_form_persists_booking_and_opens_confirmation(app):
    client = signed_in_client(app)
    page = client.get("/seanslar/1/koltuklar").get_data(as_text=True)
    links = re.findall(r'href="(/seanslar/1/rezervasyon\?seat_id=\d+)"', page)
    assert len(links) == 17
    url = links[0]
    response = client.get(url)
    assert response.status_code == 200
    assert "Seçilen koltuk <strong>A1</strong>" in response.get_data(as_text=True)
    seat_id = url.split("=")[1]
    submitted = client.post("/seanslar/1/rezervasyon", data={
        "seat_id": seat_id, "csrf_token": form_token(client, seat_id),
    })
    assert submitted.status_code == 303
    confirmation_url = submitted.headers["Location"]
    code = confirmation_url.rsplit("/", 1)[-1]
    assert re.fullmatch(r"[0-9A-F]{32}", code)
    restarted_app = create_app({"TESTING": True, "DATABASE": app.config["DATABASE"]})
    restarted_client = signed_in_client(restarted_app)
    confirmation = restarted_client.get(confirmation_url)
    assert confirmation.status_code == 200
    assert confirmation.headers["Cache-Control"] == "no-store"
    assert code in confirmation.get_data(as_text=True)
    assert "Koltuk <strong>A1</strong>" in confirmation.get_data(as_text=True)

    seats = restarted_client.get("/seanslar/1/koltuklar").get_data(as_text=True)
    assert re.search(r'seat occupied">\s*<strong>A1</strong>\s*<span>Dolu', seats)
    assert restarted_client.get(confirmation_url).status_code == 200
    with restarted_app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 2


@pytest.mark.parametrize("data", [{}, {"seat_id": "geçersiz"}, {"seat_id": "9999"}])
def test_form_rejects_missing_invalid_and_unknown_seat(app, data):
    client = signed_in_client(app)
    response = client.post("/seanslar/1/rezervasyon", data={
        **data, "csrf_token": form_token(client),
    })
    assert response.status_code == 400
    assert "geçerli bir koltuk seçin" in response.get_data(as_text=True)


def test_form_rejects_occupied_seat_on_get_and_post(app):
    client = signed_in_client(app)
    with app.app_context():
        seat_id = get_db().execute("SELECT seat_id FROM bookings").fetchone()[0]
    responses = (
        client.get(f"/seanslar/1/rezervasyon?seat_id={seat_id}"),
        client.post("/seanslar/1/rezervasyon", data={
            "seat_id": seat_id, "csrf_token": form_token(client),
        }),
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
    client = signed_in_client(app)
    response = client.post("/seanslar/1/rezervasyon", data={
        "seat_id": seat.lastrowid, "csrf_token": form_token(client),
    })
    assert response.status_code == 400
    assert "geçerli bir koltuk seçin" in response.get_data(as_text=True)


def test_form_unknown_screening_returns_turkish_404(app):
    response = app.test_client().get("/seanslar/999/rezervasyon?seat_id=1")
    assert response.status_code == 404
    assert "Sayfa Bulunamadı" in response.get_data(as_text=True)


def test_missing_and_invalid_form_tokens_cannot_create_booking(app):
    client = signed_in_client(app)
    form_token(client)
    for token in ("", "geçersiz"):
        response = client.post("/seanslar/1/rezervasyon", data={
            "seat_id": "1", "csrf_token": token,
        })
        assert response.status_code == 400
        assert "Form doğrulanamadı" in response.get_data(as_text=True)
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 1


def test_parallel_requests_book_only_once(app, monkeypatch):
    barrier = Barrier(2)
    create_booking = cinema_app.create_booking

    def book_together(screening, seat_id, user_id):
        barrier.wait(timeout=5)
        return create_booking(screening, seat_id, user_id)

    def submit():
        client = signed_in_client(app)
        return client.post("/seanslar/1/rezervasyon", data={
            "seat_id": "1", "csrf_token": form_token(client),
        })

    monkeypatch.setattr(cinema_app, "create_booking", book_together)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(submit) for _ in range(2)]
        results = [future.result(timeout=12) for future in futures]
    assert sorted(response.status_code for response in results) == [303, 409]
    conflict = next(response for response in results if response.status_code == 409)
    assert "Bu koltuk dolu" in conflict.get_data(as_text=True)
    with app.app_context():
        db = get_db()
        assert db.execute(
            "SELECT COUNT(*) FROM bookings WHERE screening_id = 1 AND seat_id = 1"
        ).fetchone()[0] == 1


def test_code_collision_retries_for_another_seat(app, monkeypatch):
    codes = iter(["a" * 32, "a" * 32, "b" * 32])
    monkeypatch.setattr(database.secrets, "token_hex", lambda _: next(codes))
    client = signed_in_client(app)
    confirmations = []
    for seat_id in (1, 2):
        response = client.post("/seanslar/1/rezervasyon", data={
            "seat_id": seat_id, "csrf_token": form_token(client, seat_id),
        })
        assert response.status_code == 303
        confirmations.append(response.headers["Location"])
    assert confirmations == ["/rezervasyonlar/" + code * 32 for code in ("A", "B")]


def test_unknown_booking_code_returns_404(app):
    response = app.test_client().get("/rezervasyonlar/unknown")
    assert response.status_code == 404
    assert "Rezervasyon bulunamadı." in response.get_data(as_text=True)
