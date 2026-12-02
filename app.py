"""Sinema Bilet Rezervasyon Sistemi — başlangıç Flask uygulaması."""

import sqlite3
from pathlib import Path

from flask import Flask, abort, render_template, request

from db import (
    close_db, get_movie, get_screening, init_db_command, list_movies,
    list_screenings, list_seats,
)
from demo import seed_demo_command


def create_app(config=None):
    """Flask uygulamasını oluştur ve sayfa yollarını tanımla."""
    app = Flask(__name__)

    app.config.from_mapping(DATABASE=Path(app.instance_path) / "cinema.sqlite3")
    if config is not None:
        app.config.update(config)
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_demo_command)

    @app.get("/")
    def home():
        """Ana sayfayı göster."""
        return render_template("index.html")

    @app.get("/filmler")
    def movies():
        """SQLite film kataloğunu göster."""
        try:
            films = list_movies()
        except sqlite3.Error:
            app.logger.exception("Film kataloğu okunamadı.")
            return render_template("movies.html", unavailable=True), 503
        return render_template("movies.html", films=films)

    @app.get("/filmler/<int(max=9223372036854775807):movie_id>/seanslar")
    def screenings(movie_id):
        """Seçilen filme ait seansları göster."""
        try:
            movie = get_movie(movie_id)
            if movie is None:
                abort(404)
            rows = list_screenings(movie_id)
        except sqlite3.Error:
            app.logger.exception("Seans listesi okunamadı.")
            return render_template("cinema_error.html", unavailable=True), 503
        return render_template("screenings.html", movie=movie, screenings=rows)

    @app.get("/seanslar/<int(max=9223372036854775807):screening_id>/koltuklar")
    def seats(screening_id):
        """Seansın dolu ve müsait koltuklarını görüntüle."""
        try:
            screening = get_screening(screening_id)
            if screening is None:
                abort(404)
            rows = list_seats(screening)
        except sqlite3.Error:
            app.logger.exception("Koltuk durumu okunamadı.")
            return render_template("cinema_error.html", unavailable=True), 503
        return render_template("seats.html", screening=screening, seats=rows)

    @app.route(
        "/seanslar/<int(max=9223372036854775807):screening_id>/rezervasyon",
        methods=["GET", "POST"],
    )
    def reservation_form(screening_id):
        """Koltuk seçimini sunucuda doğrula ve form sonucunu göster."""
        selection = request.form if request.method == "POST" else request.args
        seat_id = selection.get("seat_id", type=int)
        try:
            screening = get_screening(screening_id)
            if screening is None:
                abort(404)
            seat = next(
                (row for row in list_seats(screening) if row["id"] == seat_id),
                None,
            )
        except sqlite3.Error:
            app.logger.exception("Rezervasyon formu okunamadı.")
            return render_template("cinema_error.html", unavailable=True), 503

        if seat is None:
            return render_template(
                "reservation_form.html", screening=screening,
                error="Bu seans için geçerli bir koltuk seçin.",
            ), 400
        if seat["occupied"]:
            return render_template(
                "reservation_form.html", screening=screening,
                error="Bu koltuk dolu. Lütfen başka bir koltuk seçin.",
            ), 409
        return render_template(
            "reservation_form.html", screening=screening, seat=seat,
            confirmed=request.method == "POST",
        )

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("cinema_error.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
