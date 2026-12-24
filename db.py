"""SQLite bağlantısı, şema kurulumu ve sinema sorguları."""

import secrets
import sqlite3
import unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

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


def search_key(text):
    """Türkçe aramalarda büyük harf ve aksan farklarını kaldır."""
    normalized = unicodedata.normalize("NFKD", text.casefold()).replace("ı", "i")
    return "".join(char for char in normalized if not unicodedata.combining(char))


def get_db():
    """İstek veya komut boyunca tek bir bağlantı kullan."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.row_factory = sqlite3.Row
        g.db.create_function("search_key", 1, search_key)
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
        booking_columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(bookings)")
        }
        for name, declaration in (
            ("user_id", "INTEGER REFERENCES users(id)"),
            ("cancelled_by", "INTEGER REFERENCES users(id)"),
            ("cancelled_at", "TEXT"),
            ("cancellation_note", "TEXT"),
        ):
            if name not in booking_columns:
                connection.execute(f"ALTER TABLE bookings ADD COLUMN {name} {declaration}")
        connection.execute(
            "CREATE INDEX IF NOT EXISTS bookings_by_user ON bookings (user_id)"
        )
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
               julianday(starts_at) > julianday(?) AS bookable,
               COALESCE(strftime('%d.%m.%Y %H:%M', starts_at), starts_at) AS start_label
        FROM screenings JOIN halls ON halls.id = screenings.hall_id
        WHERE movie_id = ?
        ORDER BY bookable DESC, starts_at, screenings.id
        """,
        (cinema_now().isoformat(), movie_id),
    ).fetchall()


def get_screening(screening_id):
    """Koltuk ekranı için film, salon ve seans bilgilerini getir."""
    return get_db().execute(
        """
        SELECT screenings.id, movie_id, movies.title, movies.release_year, hall_id, price_kurus,
               julianday(starts_at) > julianday(?) AS bookable,
               halls.name AS hall_name,
               COALESCE(strftime('%d.%m.%Y %H:%M', starts_at), starts_at) AS start_label
        FROM screenings
        JOIN movies ON movies.id = screenings.movie_id
        JOIN halls ON halls.id = screenings.hall_id
        WHERE screenings.id = ?
        """,
        (cinema_now().isoformat(), screening_id),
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


def create_booking(screening, seat_id, user_id):
    """Aktif rezervasyon kaydet; koltuk doluysa None döndür."""
    db = get_db()
    with db:
        for _ in range(3):
            code = secrets.token_hex(16).upper()
            inserted = db.execute(
                """
                INSERT INTO bookings (screening_id, seat_id, hall_id, confirmation_code, user_id)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT DO NOTHING
                """,
                (screening["id"], seat_id, screening["hall_id"], code, user_id),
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


BOOKING_FIELDS = """
    bookings.id, confirmation_code, screenings.id AS screening_id, movies.title,
    halls.name AS hall_name, seats.row_label, seats.seat_number, bookings.status,
    COALESCE(strftime('%d.%m.%Y %H:%M', starts_at), starts_at) AS start_label,
    cancellation_note,
    strftime('%d.%m.%Y %H:%M', cancelled_at) AS cancelled_label
"""
CAN_CANCEL = "julianday(starts_at) > julianday(?) AND bookings.status = 'active'"
BOOKING_JOINS = """
    FROM bookings
    JOIN screenings ON screenings.id = bookings.screening_id
    JOIN movies ON movies.id = screenings.movie_id
    JOIN halls ON halls.id = bookings.hall_id
    JOIN seats ON seats.id = bookings.seat_id
"""


def cinema_now():
    """Seans tarihleri İstanbul yerel saatiyle saklanır."""
    return datetime.now(ZoneInfo("Europe/Istanbul")).replace(tzinfo=None)


def get_booking(code, user_id):
    """Hesaba ait onayı veya kodla erişilen eski misafir onayını getir."""
    return get_db().execute(
        f"""
        SELECT {BOOKING_FIELDS} {BOOKING_JOINS}
        WHERE confirmation_code = ? AND (
            user_id = ? OR (user_id IS NULL AND status = 'active')
        )
        """,
        (code, user_id),
    ).fetchone()


def list_user_bookings(user_id):
    """Hesabın aktif ve iptal edilmiş rezervasyonlarını getir."""
    return get_db().execute(
        f"""
        SELECT {BOOKING_FIELDS},
               ({CAN_CANCEL}) AS can_cancel
        {BOOKING_JOINS}
        WHERE user_id = ? ORDER BY starts_at DESC, bookings.id DESC
        """,
        (cinema_now().isoformat(), user_id),
    ).fetchall()


def list_managed_bookings(query, status, page_size, offset):
    """Yönetim ekranında eşleşen rezervasyonları ve iptal geçmişini getir."""
    return get_db().execute(
        f"""
        SELECT {BOOKING_FIELDS}, ({CAN_CANCEL}) AS can_cancel,
               owner.username AS username, actor.username AS cancelled_by_name
        {BOOKING_JOINS}
        LEFT JOIN users AS owner ON owner.id = bookings.user_id
        LEFT JOIN users AS actor ON actor.id = bookings.cancelled_by
        WHERE (? = '' OR bookings.status = ?)
          AND (? = '' OR instr(
              search_key(COALESCE(owner.username, 'Misafir') || ' ' || movies.title ||
                         ' ' || seats.row_label || seats.seat_number ||
                         ' ' || confirmation_code || ' ' || halls.name), ?
          ) > 0)
        ORDER BY COALESCE(can_cancel, 0) DESC, starts_at DESC, bookings.id DESC
        LIMIT ? OFFSET ?
        """,
        (cinema_now().isoformat(), status, status, query, query, page_size, offset),
    ).fetchall()


def cancel_booking(booking_id, actor_id, *, admin_note=None):
    """Aktif kaydı iptal et ve aynı işlemde yapan hesabı ve zamanı sakla."""
    db = get_db()
    now = cinema_now().isoformat()
    with db:
        updated = db.execute(
            """
            UPDATE bookings
            SET status = 'cancelled', cancelled_by = ?, cancelled_at = ?, cancellation_note = ?
            WHERE id = ? AND status = 'active'
              AND (
                  (user_id = ? AND ? IS NULL)
                  OR (? IS NOT NULL AND EXISTS (
                      SELECT 1 FROM users WHERE id = ? AND role = 'admin'
                  ))
              )
              AND screening_id IN (
                  SELECT id FROM screenings WHERE julianday(starts_at) > julianday(?)
              )
            """,
            (actor_id, now, admin_note, booking_id, actor_id, admin_note,
             admin_note, actor_id, now),
        )
        return updated.rowcount == 1
