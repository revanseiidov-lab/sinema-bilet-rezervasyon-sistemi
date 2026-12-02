"""SQLite bağlantısı, şema kurulumu ve sinema sorguları."""

import secrets
import sqlite3
from pathlib import Path

import click
from flask import current_app, g
from flask.cli import with_appcontext


DEMO_MOVIES = (
    ("Kıyıdaki Fener", "Drama", 96, "Bir balıkçı, yıllar sonra kasabasına döner.", 2021),
    ("Son Tren", "Gerilim", 105, "Gece yolcuları kapanan bir istasyonda kalır.", 2022),
    ("Kâğıttan Kanatlar", "Animasyon", 82, "İki kardeş uçabilen bir oyuncak yapar.", 2023),
    ("Mavi Yörünge", "Bilim Kurgu", 112, "Bir ekip uzak bir uydudan sinyal alır.", 2024),
    ("Pazar Sabahı", "Komedi", 91, "Mahalle pazarı bir yemek yarışmasına dönüşür.", 2025),
    ("Sessiz Bahçe", "Gizem", 101, "Bir bahçıvan eski bir defteri araştırır.", 2026),
)


def get_db():
    """İstek veya komut boyunca tek bir bağlantı kullan."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    """Uygulama bağlamı kapandığında bağlantıyı bırak."""
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    """Şemayı ve örnek filmleri tek işlemde, mevcut veriyi koruyarak hazırla."""
    Path(current_app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    connection = get_db()
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with connection:
        # executescript yeni işlemi betik içinde başlatır.
        connection.executescript("BEGIN IMMEDIATE;\n" + schema)
        user_columns = {row["name"] for row in connection.execute("PRAGMA table_info(users)")}
        if "role" not in user_columns:
            connection.execute("""
                ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'viewer'
                CHECK (role IN ('viewer', 'admin'))
            """)
        connection.executemany(
            """
            INSERT INTO movies (title, genre, duration_minutes, description, release_year)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(title, release_year) DO NOTHING
            """,
            DEMO_MOVIES,
        )


def list_movies():
    """Katalog alanlarını belirli bir sırayla getir."""
    return get_db().execute(
        """
        SELECT title, genre, duration_minutes, description, release_year, id
        FROM movies
        ORDER BY title, release_year
        """
    ).fetchall()


@click.command("init-db")
@with_appcontext
def init_db_command():
    """Veritabanı şemasını ve örnek filmleri hazırla."""
    init_db()
    click.echo("Film veritabanı hazır.")


def get_movie(movie_id):
    """Kimliğe göre filmin katalog bilgilerini getir."""
    return get_db().execute(
        """
        SELECT id, title, genre, duration_minutes, description, release_year
        FROM movies WHERE id = ?
        """,
        (movie_id,),
    ).fetchone()


def list_screenings(movie_id):
    """Filmin seanslarını başlangıç saatine göre sırala."""
    return get_db().execute(
        """
        SELECT screenings.id, halls.name AS hall_name, price_kurus,
               COALESCE(strftime('%d.%m.%Y %H:%M', starts_at), starts_at) AS start_label
        FROM screenings JOIN halls ON halls.id = screenings.hall_id
        WHERE movie_id = ?
        ORDER BY starts_at, screenings.id
        """,
        (movie_id,),
    ).fetchall()


def get_screening(screening_id):
    """Koltuk ekranı için film, salon ve seans bilgilerini getir."""
    return get_db().execute(
        """
        SELECT screenings.id, movie_id, movies.title, hall_id, halls.name AS hall_name,
               COALESCE(strftime('%d.%m.%Y %H:%M', starts_at), starts_at) AS start_label
        FROM screenings
        JOIN movies ON movies.id = screenings.movie_id
        JOIN halls ON halls.id = screenings.hall_id
        WHERE screenings.id = ?
        """,
        (screening_id,),
    ).fetchone()


def list_seats(screening):
    """Seansın salonundaki koltukları aktif rezervasyona göre işaretle."""
    return get_db().execute(
        """
        SELECT seats.id, row_label, seat_number,
               EXISTS (
                   SELECT 1 FROM bookings
                   WHERE screening_id = ? AND seat_id = seats.id AND status = 'active'
               ) AS occupied
        FROM seats
        WHERE hall_id = ?
        ORDER BY row_label, seat_number
        """,
        (screening["id"], screening["hall_id"]),
    ).fetchall()


def create_booking(screening, seat_id):
    """Aktif rezervasyon kaydet; koltuk doluysa None döndür."""
    db = get_db()
    with db:
        for _ in range(3):
            code = secrets.token_hex(16).upper()
            inserted = db.execute(
                """
                INSERT INTO bookings (screening_id, seat_id, hall_id, confirmation_code)
                VALUES (?, ?, ?, ?)
                ON CONFLICT DO NOTHING
                """,
                (screening["id"], seat_id, screening["hall_id"], code),
            )
            if inserted.rowcount == 1:
                return code

            occupied = db.execute(
                """
                SELECT 1 FROM bookings
                WHERE screening_id = ? AND seat_id = ? AND status = 'active'
                """,
                (screening["id"], seat_id),
            ).fetchone()
            if occupied:
                return None
    raise sqlite3.OperationalError("Benzersiz rezervasyon kodu oluşturulamadı.")


def get_booking(code):
    """Onay koduna ait kaydı ve gösterim bilgilerini getir."""
    return get_db().execute(
        """
        SELECT confirmation_code, screenings.id AS screening_id, movies.title,
               halls.name AS hall_name, seats.row_label, seats.seat_number,
               COALESCE(strftime('%d.%m.%Y %H:%M', starts_at), starts_at) AS start_label
        FROM bookings
        JOIN screenings ON screenings.id = bookings.screening_id
        JOIN movies ON movies.id = screenings.movie_id
        JOIN halls ON halls.id = bookings.hall_id
        JOIN seats ON seats.id = bookings.seat_id
        WHERE confirmation_code = ? AND status = 'active'
        """,
        (code,),
    ).fetchone()
