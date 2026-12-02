"""Hafta 03 SQLite şeması ve rezervasyon veri bütünlüğü testleri."""

import sqlite3
from contextlib import closing

import pytest

import db as database
from app import create_app
from db import get_db, init_db


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": tmp_path / "schema.sqlite3"})


@pytest.fixture
def connection(app):
    with app.app_context():
        init_db()
        db = get_db()
        with db:
            db.execute("INSERT INTO halls (id, name) VALUES (1, 'Salon 1'), (2, 'Salon 2')")
            db.execute(
                """
                INSERT INTO seats (id, hall_id, row_label, seat_number)
                VALUES (1, 1, 'A', 1), (2, 1, 'A', 2), (3, 2, 'A', 1)
                """
            )
            db.execute(
                """
                INSERT INTO screenings (id, movie_id, hall_id, starts_at, price_kurus)
                SELECT 1, id, 1, '2026-12-01T19:00:00', 15000
                FROM movies ORDER BY id LIMIT 1
                """
            )
        yield db


def test_init_creates_all_tables_and_enables_foreign_keys(app):
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert result.exit_code == 0, result.output
    with app.app_context():
        db = get_db()
        tables = db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        assert {row["name"] for row in tables} == {
            "movies", "halls", "seats", "screenings", "bookings", "users",
        }
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"


def test_init_preserves_existing_catalog(app):
    # Hafta 02 veritabanında yalnızca movies tablosu vardı.
    with closing(sqlite3.connect(app.config["DATABASE"])) as legacy, legacy:
        legacy.executescript("""
            CREATE TABLE movies (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                description TEXT NOT NULL,
                release_year INTEGER NOT NULL,
                UNIQUE (title, release_year)
            );
            INSERT INTO movies VALUES
                (40, 'Kıyıdaki Fener', 'Drama', 96, 'Değiştirilmiş açıklama.', 2021);
        """)

    for _ in range(2):
        result = app.test_cli_runner().invoke(args=["init-db"])
        assert result.exit_code == 0, result.output

    with app.app_context():
        db = get_db()
        row = db.execute("SELECT description FROM movies WHERE id = 40").fetchone()
        assert row["description"] == "Değiştirilmiş açıklama."
        assert db.execute("SELECT COUNT(*) FROM movies").fetchone()[0] == 6
        assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 0
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []

    response = app.test_client().get("/filmler")
    assert response.status_code == 200
    assert "Değiştirilmiş açıklama." in response.get_data(as_text=True)


def test_failed_seed_rolls_back_schema(app, monkeypatch):
    invalid_movie = ("Geçersiz Film", "Drama", -1, "Test kaydı", 2026)
    monkeypatch.setattr(database, "DEMO_MOVIES", database.DEMO_MOVIES + (invalid_movie,))
    result = app.test_cli_runner().invoke(args=["init-db"])
    assert isinstance(result.exception, sqlite3.IntegrityError)
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall() == []


def test_screening_rejects_missing_movie(connection):
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"), connection:
        connection.execute(
            """
            INSERT INTO screenings (movie_id, hall_id, starts_at, price_kurus)
            VALUES (9999, 1, '2026-12-01T20:30:00', 15000)
            """
        )


def test_duplicate_seat_is_rejected(connection):
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"), connection:
        connection.execute(
            "INSERT INTO seats (hall_id, row_label, seat_number) VALUES (1, 'A', 1)"
        )


def add_booking(connection, seat_id, code):
    connection.execute(
        """
        INSERT INTO bookings (screening_id, seat_id, hall_id, confirmation_code)
        VALUES (1, ?, 1, ?)
        """,
        (seat_id, code),
    )


def test_booking_rejects_seat_from_another_hall(connection):
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"), connection:
        add_booking(connection, 3, "KOD-A")


def test_booking_rejects_duplicate_confirmation_code(connection):
    with connection:
        add_booking(connection, 1, "KOD-A")
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"), connection:
        add_booking(connection, 2, "KOD-A")


def test_second_connection_cannot_book_same_seat(app, connection):
    with connection:
        add_booking(connection, 1, "KOD-A")

    with app.app_context():
        other_connection = get_db()
        assert other_connection is not connection
        with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"), other_connection:
            add_booking(other_connection, 1, "KOD-B")
        with other_connection:
            add_booking(other_connection, 2, "KOD-B")

    rows = connection.execute("SELECT seat_id FROM bookings ORDER BY seat_id")
    assert [row["seat_id"] for row in rows] == [1, 2]


def test_cancelled_booking_releases_seat_in_database(connection):
    with connection:
        add_booking(connection, 1, "KOD-A")
        connection.execute("UPDATE bookings SET status = 'cancelled'")
        add_booking(connection, 1, "KOD-B")
    rows = connection.execute("SELECT status FROM bookings ORDER BY id")
    assert [row["status"] for row in rows] == ["cancelled", "active"]
