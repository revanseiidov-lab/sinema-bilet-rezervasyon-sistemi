"""Kullanıcı kaydı, oturum ve form doğrulaması."""

import secrets
import sqlite3
import unicodedata
from functools import wraps

import click
from flask import (
    Blueprint, current_app, flash, g, redirect, render_template, request,
    session, url_for,
)
from flask.cli import with_appcontext
from werkzeug.security import check_password_hash, generate_password_hash

from db import cancel_booking, get_db, init_db, list_managed_bookings, search_key


auth = Blueprint("auth", __name__)
# Python 3.9 macOS kurulumunda scrypt bulunmayabilir.
PASSWORD_HASH_METHOD = "pbkdf2:sha256:600000"
UNKNOWN_PASSWORD_HASH = generate_password_hash(
    secrets.token_urlsafe(32), method=PASSWORD_HASH_METHOD
)


def csrf_token():
    """Oturuma ait form belirtecini hazırla."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def valid_csrf():
    """POST belirtecini oturumdaki değerle karşılaştır."""
    sent = request.form.get("csrf_token", "")
    saved = session.get("csrf_token", "")
    return bool(saved) and secrets.compare_digest(
        sent.encode("utf-8"), saved.encode("utf-8")
    )


def unavailable():
    current_app.logger.exception("Hesap veritabanı kullanılamadı.")
    return render_template("cinema_error.html", unavailable=True), 503


@auth.before_app_request
def load_account():
    """Oturum kimliği varsa hesap bilgilerini yükle."""
    g.user = None
    user_id = session.get("user_id")
    if user_id is not None:
        try:
            g.user = get_db().execute(
                "SELECT id, username, role FROM users WHERE id = ?", (user_id,)
            ).fetchone()
        except sqlite3.Error:
            return unavailable()
        if g.user is None:
            session.clear()


def entered_username():
    return normalize_username(request.form.get("username", ""))


def normalize_username(username):
    return unicodedata.normalize("NFKC", username).strip()


def valid_username(username):
    return 3 <= len(username) <= 30 and all(
        char.isalnum() or char == "_" for char in username
    )


@auth.route("/kayit", methods=["GET", "POST"])
def register():
    """Yeni hesabı SQLite'a parola özeti ile kaydet."""
    if g.user is not None:
        return redirect(url_for("auth.account"))
    if request.method == "GET":
        return render_template("auth_form.html", mode="register", token=csrf_token())

    if not valid_csrf():
        return render_template(
            "auth_form.html", mode="register", token=csrf_token(),
            error="Form doğrulanamadı. Lütfen tekrar deneyin.",
        ), 400
    username = entered_username()
    password = request.form.get("password", "")
    error = None
    if not valid_username(username):
        error = "Kullanıcı adı 3–30 karakter olmalı ve harf, rakam veya alt çizgi içermelidir."
    elif not 8 <= len(password) <= 128:
        error = "Parola 8–128 karakter olmalıdır."
    if error:
        return render_template(
            "auth_form.html", mode="register", token=csrf_token(),
            username=username, error=error,
        ), 400

    try:
        created = insert_user(username, password)
    except sqlite3.Error:
        return unavailable()
    if not created:
        return render_template(
            "auth_form.html", mode="register", token=csrf_token(),
            username=username, error="Bu kullanıcı adı zaten kullanılıyor.",
        ), 409

    flash("Hesabınız oluşturuldu. Şimdi giriş yapabilirsiniz.")
    return redirect(url_for("auth.login"), code=303)


@auth.route("/giris", methods=["GET", "POST"])
def login():
    """Parolayı doğrula ve oturumu yeniden oluştur."""
    if g.user is not None:
        return redirect(url_for("auth.account"))
    if request.method == "GET":
        return render_template("auth_form.html", mode="login", token=csrf_token())

    if not valid_csrf():
        return render_template(
            "auth_form.html", mode="login", token=csrf_token(),
            error="Form doğrulanamadı. Lütfen tekrar deneyin.",
        ), 400
    username = entered_username()
    password = request.form.get("password", "")
    user = None
    if valid_username(username):
        try:
            user = get_db().execute(
                "SELECT id, password_hash, role FROM users WHERE username_key = ?",
                (username.casefold(),),
            ).fetchone()
        except sqlite3.Error:
            return unavailable()
    candidate_hash = user["password_hash"] if user else UNKNOWN_PASSWORD_HASH
    authenticated = 8 <= len(password) <= 128 and check_password_hash(candidate_hash, password)
    if not authenticated or user is None:
        return render_template(
            "auth_form.html", mode="login", token=csrf_token(),
            username=username, error="Kullanıcı adı veya parola hatalı.",
        ), 401

    pending_booking = session.get("pending_booking")
    session.clear()
    session["user_id"] = user["id"]
    if pending_booking:
        screening_id, seat_id = pending_booking
        return redirect(url_for(
            "reservation_form", screening_id=screening_id, seat_id=seat_id,
        ), code=303)
    destination = "auth.admin_dashboard" if user["role"] == "admin" else "auth.account"
    return redirect(url_for(destination), code=303)


@auth.get("/hesabim")
def account():
    """Yalnızca doğrulanmış oturumun hesap sayfasını aç."""
    if g.user is None:
        return redirect(url_for("auth.login"))
    return render_template("account.html", token=csrf_token()), {"Cache-Control": "no-store"}


@auth.post("/cikis")
def logout():
    """Geçerli form isteğiyle oturumu sonlandır."""
    if not valid_csrf():
        return render_template(
            "account.html", token=csrf_token(),
            error="Form doğrulanamadı. Lütfen tekrar deneyin.",
        ), 400
    session.clear()
    return redirect(url_for("home"), code=303)


def insert_user(username, password, role="viewer"):
    """Yeni hesap ekle; mevcut hesabın rolünü veya parolasını değiştirme."""
    password_hash = generate_password_hash(password, method=PASSWORD_HASH_METHOD)
    db = get_db()
    with db:
        inserted = db.execute(
            """
            INSERT INTO users (username, username_key, password_hash, role)
            VALUES (?, ?, ?, ?) ON CONFLICT(username_key) DO NOTHING
            """,
            (username, username.casefold(), password_hash, role),
        )
    return inserted.rowcount == 1


@click.command("create-admin")
@click.argument("username")
@click.password_option()
@with_appcontext
def create_admin_command(username, password):
    """Yerel yönetici hesabı oluştur; parolayı ekranda gösterme."""
    username = normalize_username(username)
    if not valid_username(username):
        raise click.ClickException("Kullanıcı adı 3–30 harf, rakam veya alt çizgi içermelidir.")
    if not 8 <= len(password) <= 128:
        raise click.ClickException("Parola 8–128 karakter olmalıdır.")
    try:
        init_db()
        created = insert_user(username, password, role="admin")
    except sqlite3.Error:
        raise click.ClickException("Yönetici hesabı kaydedilemedi.") from None
    if not created:
        raise click.ClickException("Bu kullanıcı adı zaten kullanılıyor.")
    click.echo(f"Yönetici hesabı oluşturuldu: {username}")


def admin_required(view):
    """Yönetim sayfalarını ve işlemlerini yalnızca yöneticilere aç."""
    @wraps(view)
    def protected(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"), code=303 if request.method == "POST" else 302)
        if g.user["role"] != "admin":
            return render_template("admin_dashboard.html", denied=True), 403
        return view(*args, **kwargs)

    return protected


@auth.get("/yonetim")
@admin_required
def admin_dashboard():
    """Katalog, seans ve aktif rezervasyon sayılarını yöneticilere göster."""
    try:
        summary = get_db().execute(
            """
            SELECT (SELECT COUNT(*) FROM movies) AS movies,
                   (SELECT COUNT(*) FROM halls) AS halls,
                   (SELECT COUNT(*) FROM screenings) AS screenings,
                   (SELECT COUNT(*) FROM bookings WHERE status = 'active') AS active_bookings
            """
        ).fetchone()
    except sqlite3.Error:
        return unavailable()
    return render_template("admin_dashboard.html", summary=summary), {
        "Cache-Control": "no-store",
    }


@auth.get("/yonetim/rezervasyonlar")
@admin_required
def manage_bookings():
    """Film, kullanıcı, koltuk veya kod ile rezervasyonları filtrele."""
    query = request.args.get("q", "").strip()[:100]
    status = request.args.get("durum", "")
    if status not in ("active", "cancelled"):
        status = ""
    page = max(1, min(request.args.get("sayfa", 1, type=int), 100_000))
    page_size = 20
    try:
        bookings = list_managed_bookings(
            search_key(query), status, page_size + 1, (page - 1) * page_size,
        )
    except sqlite3.Error:
        return unavailable()
    return render_template(
        "admin_bookings.html", bookings=bookings[:page_size], token=csrf_token(),
        query=query, status=status, page=page, has_next=len(bookings) > page_size,
    ), {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}


@auth.post("/yonetim/rezervasyonlar/<int(max=9223372036854775807):booking_id>/iptal")
@admin_required
def admin_cancel_booking(booking_id):
    """Yöneticinin gerekçeli iptalini doğrula ve kayıt altına al."""
    if not valid_csrf():
        return render_template(
            "cinema_error.html", error_title="Geçersiz İstek",
            not_found_message="Form doğrulanamadı.",
        ), 400

    note = request.form.get("note", "").strip()
    if not 5 <= len(note) <= 160:
        flash("İptal gerekçesi 5–160 karakter olmalıdır.", "error")
    else:
        try:
            cancelled = cancel_booking(booking_id, g.user["id"], admin_note=note)
        except sqlite3.Error:
            return unavailable()
        if cancelled:
            flash("Rezervasyon iptal edildi. Koltuk yeniden müsait.")
        else:
            flash("Bu rezervasyon iptal edilemiyor.", "error")
    return redirect(url_for(
        "auth.manage_bookings", q=request.args.get("q", "")[:100],
        durum=request.args.get("durum", ""), sayfa=request.args.get("sayfa", 1, type=int),
    ), code=303)
