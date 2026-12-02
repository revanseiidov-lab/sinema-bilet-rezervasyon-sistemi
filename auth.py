"""Kullanıcı kaydı, oturum ve form doğrulaması."""

import secrets
import sqlite3
import unicodedata

from flask import (
    Blueprint, current_app, flash, g, redirect, render_template, request,
    session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db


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
                "SELECT id, username FROM users WHERE id = ?", (user_id,)
            ).fetchone()
        except sqlite3.Error:
            return unavailable()
        if g.user is None:
            session.clear()


def entered_username():
    return unicodedata.normalize("NFKC", request.form.get("username", "")).strip()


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
        password_hash = generate_password_hash(password, method=PASSWORD_HASH_METHOD)
        db = get_db()
        with db:
            inserted = db.execute(
                """
                INSERT INTO users (username, username_key, password_hash)
                VALUES (?, ?, ?) ON CONFLICT(username_key) DO NOTHING
                """,
                (username, username.casefold(), password_hash),
            )
    except sqlite3.Error:
        return unavailable()
    if inserted.rowcount != 1:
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
                "SELECT id, password_hash FROM users WHERE username_key = ?",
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

    session.clear()
    session["user_id"] = user["id"]
    return redirect(url_for("auth.account"), code=303)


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
