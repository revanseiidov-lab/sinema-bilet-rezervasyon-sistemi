"""Sinema Bilet Rezervasyon Sistemi — başlangıç Flask uygulaması."""

import os
import secrets
import sqlite3
import unicodedata
from pathlib import Path

from flask import (
    Flask, abort, make_response, redirect, render_template, request, session, url_for,
)

from db import (
    close_db, create_booking, get_booking, get_movie, get_screening, init_db_command,
    list_movies, list_screenings, list_seats,
)
from demo import seed_demo_command
from film_art import FEATURED_FILM, poster_for


def search_key(text):
    """Türkçe başlıkları büyük harf ve aksan farklarından bağımsız karşılaştır."""
    normalized = unicodedata.normalize("NFKD", text.casefold()).replace("ı", "i")
    return "".join(char for char in normalized if not unicodedata.combining(char))


def create_app(config=None):
    """Flask uygulamasını oluştur ve sayfa yollarını tanımla."""
    app = Flask(__name__)

    app.config.from_mapping(
        DATABASE=Path(app.instance_path) / "cinema.sqlite3",
        SECRET_KEY=os.environ.get("CINEMA_SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if config is not None:
        app.config.update(config)
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_demo_command)
    app.add_template_global(poster_for)

    @app.get("/")
    def home():
        """İzlenebilecek filmleri ve seans bağlantılarını göster."""
        try:
            films = list_movies()
        except sqlite3.Error:
            app.logger.warning("Ana sayfada film kataloğu okunamadı.")
            films = []
        featured = next(
            (film for film in films if (film["title"], film["release_year"]) == FEATURED_FILM),
            None,
        )
        return render_template("index.html", featured=featured, films=films)

    @app.get("/filmler")
    def movies():
        """SQLite film kataloğunu göster."""
        try:
            films = list_movies()
        except sqlite3.Error:
            app.logger.exception("Film kataloğu okunamadı.")
            return render_template("movies.html", unavailable=True), 503
        query = request.args.get("q", "").strip()
        genre = request.args.get("genre", "").strip()
        genres = sorted({film["genre"] for film in films}, key=search_key)
        needle = search_key(query)
        matches = [
            film for film in films
            if (not genre or film["genre"] == genre)
            and needle in search_key(film["title"])
        ]
        return render_template(
            "movies.html", films=matches, genres=genres, query=query, genre=genre,
        )

    @app.get("/filmler/<int(max=9223372036854775807):movie_id>")
    def movie_detail(movie_id):
        """Filmin bilgilerini ve seans bağlantısını göster."""
        try:
            film = get_movie(movie_id)
        except sqlite3.Error:
            app.logger.exception("Film ayrıntısı okunamadı.")
            return render_template("cinema_error.html", unavailable=True), 503
        if film is None:
            abort(404)
        return render_template("movie_detail.html", film=film)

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
        """Seçilen müsait koltuğu doğrula ve rezervasyonu oluştur."""
        submitting = request.method == "POST"
        if submitting:
            sent_token = request.form.get("csrf_token", "")
            saved_token = session.get("reservation_token", "")
            if not saved_token or not secrets.compare_digest(
                sent_token.encode("utf-8"), saved_token.encode("utf-8")
            ):
                return render_template(
                    "reservation_form.html", screening_id=screening_id,
                    error="Form doğrulanamadı. Koltuk planından tekrar deneyin.",
                ), 400

        selection = request.form if submitting else request.args
        seat_id = selection.get("seat_id", type=int)
        try:
            screening = get_screening(screening_id)
            if screening is None:
                abort(404)
            seat = next(
                (row for row in list_seats(screening) if row["id"] == seat_id),
                None,
            )
            if seat is None:
                return render_template(
                    "reservation_form.html", screening=screening,
                    error="Bu seans için geçerli bir koltuk seçin.",
                ), 400
            if not seat["occupied"] and submitting:
                code = create_booking(screening, seat["id"])
                if code is not None:
                    return redirect(url_for("booking_confirmation", code=code), code=303)
            if seat["occupied"] or submitting:
                return render_template(
                    "reservation_form.html", screening=screening,
                    error="Bu koltuk dolu. Lütfen başka bir koltuk seçin.",
                ), 409
        except sqlite3.Error:
            app.logger.exception("Rezervasyon işlemi tamamlanamadı.")
            return render_template("cinema_error.html", unavailable=True), 503

        if "reservation_token" not in session:
            session["reservation_token"] = secrets.token_urlsafe(32)
        return render_template(
            "reservation_form.html", screening=screening, seat=seat,
            csrf_token=session["reservation_token"],
        )

    @app.get("/rezervasyonlar/<code>")
    def booking_confirmation(code):
        """Kayıtlı rezervasyonun onay bilgilerini göster."""
        try:
            booking = get_booking(code)
        except sqlite3.Error:
            app.logger.exception("Rezervasyon onayı okunamadı.")
            return render_template("cinema_error.html", unavailable=True), 503
        if booking is None:
            return render_template(
                "cinema_error.html", not_found_message="Rezervasyon bulunamadı.",
            ), 404
        response = make_response(render_template("booking_confirmation.html", booking=booking))
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("cinema_error.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
