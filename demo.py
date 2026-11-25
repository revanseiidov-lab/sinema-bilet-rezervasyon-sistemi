"""Seans ve koltuk ekranları için isteğe bağlı örnek veriler."""

import click
from flask.cli import with_appcontext

from db import DEMO_MOVIES, get_db, init_db

DEMO_HALL = "Örnek Salon"
FIRST_START = "2026-12-04T19:00:00"


@click.command("seed-demo")
@with_appcontext
def seed_demo_command():
    """Kurgusal seansları ve bir örnek dolu koltuğu ekle."""
    init_db()
    db = get_db()
    with db:
        db.execute(
            "INSERT INTO halls (name) VALUES (?) ON CONFLICT(name) DO NOTHING",
            (DEMO_HALL,),
        )
        hall_id = db.execute(
            "SELECT id FROM halls WHERE name = ?", (DEMO_HALL,)
        ).fetchone()["id"]
        db.executemany(
            """
            INSERT INTO seats (hall_id, row_label, seat_number) VALUES (?, ?, ?)
            ON CONFLICT(hall_id, row_label, seat_number) DO NOTHING
            """,
            ((hall_id, row, number) for row in "ABC" for number in range(1, 7)),
        )
        screenings = [
            (hall_id, f"2026-12-{day:02d}T19:00:00", 15000, movie[0], movie[4])
            for day, movie in enumerate(DEMO_MOVIES, start=4)
        ]
        first_title, _, _, _, first_year = DEMO_MOVIES[0]
        screenings.append((hall_id, "2026-12-04T21:00:00", 17550, first_title, first_year))
        db.executemany(
            """
            INSERT INTO screenings (movie_id, hall_id, starts_at, price_kurus)
            SELECT id, ?, ?, ? FROM movies WHERE title = ? AND release_year = ?
            ON CONFLICT(hall_id, starts_at) DO NOTHING
            """,
            screenings,
        )
        db.execute(
            """
            INSERT INTO bookings (screening_id, seat_id, hall_id, confirmation_code)
            SELECT screenings.id, seats.id, screenings.hall_id, ?
            FROM screenings
            JOIN movies ON movies.id = screenings.movie_id
            JOIN seats ON seats.hall_id = screenings.hall_id
            WHERE screenings.hall_id = ? AND starts_at = ?
              AND movies.title = ? AND movies.release_year = ?
              AND seats.row_label = 'B' AND seats.seat_number = 3
            ON CONFLICT DO NOTHING
            """,
            ("ORNEK-KOLTUK-B3", hall_id, FIRST_START, first_title, first_year),
        )
    click.echo("Örnek seanslar ve koltuklar hazır.")
