"""Kayıt, parola saklama, oturum ve mevcut SQLite verisi."""

import re

import pytest
from werkzeug.security import check_password_hash

from app import create_app
from db import get_db


PASSWORD = "DenemeParola-49"


@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": tmp_path / "accounts.sqlite3"})
    assert app.test_cli_runner().invoke(args=["seed-demo"]).exit_code == 0
    return app


def token_for(client, path):
    page = client.get(path)
    assert page.status_code == 200
    return re.search(r'name="csrf_token" value="([^"]+)"', page.get_data(as_text=True))[1]


def submit_credentials(client, path, username, password=PASSWORD):
    return client.post(path, data={
        "username": username, "password": password, "csrf_token": token_for(client, path),
    })


def test_registration_stores_salted_hashes_and_requires_login(app):
    client = app.test_client()
    for name in ("Deneme", "Bir_Baska"):
        response = submit_credentials(client, "/kayit", name)
        assert response.status_code == 303
        assert response.headers["Location"] == "/giris"
    assert client.get("/hesabim").headers["Location"] == "/giris"
    with app.app_context():
        hashes = [row[0] for row in get_db().execute("SELECT password_hash FROM users")]
    assert len(hashes) == len(set(hashes)) == 2
    for password_hash in hashes:
        assert PASSWORD not in password_hash
        assert password_hash.startswith("pbkdf2:sha256:600000$")
        assert check_password_hash(password_hash, PASSWORD)


def test_duplicate_usernames_are_case_insensitive(app):
    client = app.test_client()
    assert submit_credentials(client, "/kayit", "PerdeTest").status_code == 303
    duplicate = submit_credentials(client, "/kayit", "perDEtest")
    assert duplicate.status_code == 409
    assert "zaten kullanılıyor" in duplicate.get_data(as_text=True)
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1


@pytest.mark.parametrize(("name", "password", "message"), [
    (" ", PASSWORD, "Kullanıcı adı 3–30 karakter"),
    ("soru işareti?", PASSWORD, "Kullanıcı adı 3–30 karakter"),
    ("Deneme", "kısa", "Parola 8–128 karakter"),
])
def test_registration_validates_input(app, name, password, message):
    response = submit_credentials(app.test_client(), "/kayit", name, password)
    assert response.status_code == 400
    assert message in response.get_data(as_text=True)


def test_login_and_logout_protect_account_and_rotate_form_token(app):
    client = app.test_client()
    assert submit_credentials(client, "/kayit", "Seyirci").status_code == 303
    login_token = token_for(client, "/giris")
    login = client.post("/giris", data={
        "username": "SEYIRCI", "password": PASSWORD, "csrf_token": login_token,
    })
    assert login.status_code == 303
    assert login.headers["Location"] == "/hesabim"
    assert "HttpOnly" in login.headers["Set-Cookie"]
    assert "SameSite=Lax" in login.headers["Set-Cookie"]
    account = client.get("/hesabim")
    assert "Seyirci" in account.get_data(as_text=True)
    assert account.headers["Cache-Control"] == "no-store"
    logout_token = token_for(client, "/hesabim")
    assert logout_token != login_token

    blocked = client.post("/cikis", data={"csrf_token": login_token})
    assert blocked.status_code == 400
    assert client.get("/hesabim").status_code == 200
    assert client.get("/cikis").status_code == 405
    assert client.post("/cikis", data={"csrf_token": logout_token}).status_code == 303
    assert client.get("/hesabim").headers["Location"] == "/giris"


def test_bad_password_and_unknown_user_have_same_error(app):
    client = app.test_client()
    assert submit_credentials(client, "/kayit", "Deneme").status_code == 303
    for username in ("Deneme", "Bilinmeyen"):
        failed = submit_credentials(client, "/giris", username, "YanlisParola-18")
        assert failed.status_code == 401
        assert "Kullanıcı adı veya parola hatalı." in failed.get_data(as_text=True)
    assert client.get("/hesabim").headers["Location"] == "/giris"


@pytest.mark.parametrize("path", ["/kayit", "/giris"])
def test_auth_post_rejects_missing_or_other_sessions_token(app, path):
    first = app.test_client()
    second = app.test_client()
    other_token = token_for(first, path)
    for value in ("", other_token):
        rejected = second.post(path, data={
            "username": "Deneme", "password": PASSWORD, "csrf_token": value,
        })
        assert rejected.status_code == 400
        assert "Form doğrulanamadı" in rejected.get_data(as_text=True)
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_initialization_adds_users_without_changing_legacy_movies_or_bookings(app):
    with app.app_context():
        db = get_db()
        with db:
            db.execute("DROP TABLE users")
        films = [tuple(row) for row in db.execute("SELECT * FROM movies ORDER BY id")]
        bookings = [tuple(row) for row in db.execute("SELECT * FROM bookings ORDER BY id")]
    for _ in range(2):
        assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        db = get_db()
        assert [tuple(row) for row in db.execute("SELECT * FROM movies ORDER BY id")] == films
        assert [tuple(row) for row in db.execute("SELECT * FROM bookings ORDER BY id")] == bookings
        assert db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0


def test_admin_cli_creates_admin_and_login_opens_dashboard(app):
    runner = app.test_cli_runner()
    created = runner.invoke(args=["create-admin", "Perde_Admin"], input=f"{PASSWORD}\n{PASSWORD}\n")
    assert created.exit_code == 0, created.output
    assert PASSWORD not in created.output

    client = app.test_client()
    assert client.get("/yonetim").headers["Location"] == "/giris"
    login = submit_credentials(client, "/giris", "Perde_Admin")
    assert login.status_code == 303
    assert login.headers["Location"] == "/yonetim"
    response = client.get("/yonetim")
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    page = response.get_data(as_text=True)
    assert "Yönetim Paneli" in page
    assert "<dt>Filmler</dt><dd>6</dd>" in page
    assert "<dt>Seanslar</dt><dd>7</dd>" in page


def test_registration_cannot_grant_admin_and_cli_cannot_overwrite_existing_user(app):
    client = app.test_client()
    response = client.post("/kayit", data={
        "username": "normal", "password": PASSWORD, "role": "admin",
        "csrf_token": token_for(client, "/kayit"),
    })
    assert response.status_code == 303
    other_password = "FarkliParola-49"
    duplicate = app.test_cli_runner().invoke(
        args=["create-admin", "Normal"], input=f"{other_password}\n{other_password}\n",
    )
    assert duplicate.exit_code != 0
    assert "zaten kullanılıyor" in duplicate.output
    login = submit_credentials(client, "/giris", "normal")
    assert login.headers["Location"] == "/hesabim"
    response = client.get("/yonetim")
    assert response.status_code == 403
    assert "yalnızca yöneticiler" in response.get_data(as_text=True)


def test_role_migration_preserves_existing_account_and_defaults_to_viewer(app):
    client = app.test_client()
    assert submit_credentials(client, "/kayit", "EskiHesap").status_code == 303
    with app.app_context():
        db = get_db()
        with db:
            db.execute("ALTER TABLE users RENAME TO users_new")
            db.execute("""
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY, username TEXT NOT NULL,
                    username_key TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL
                )
            """)
            db.execute("INSERT INTO users SELECT id, username, username_key, password_hash FROM users_new")
            db.execute("DROP TABLE users_new")
        existing = tuple(db.execute("SELECT * FROM users").fetchone())

    for _ in range(2):
        assert app.test_cli_runner().invoke(args=["init-db"]).exit_code == 0
    with app.app_context():
        assert tuple(get_db().execute("SELECT * FROM users").fetchone()) == (*existing, "viewer")
        assert get_db().execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 1
    assert submit_credentials(client, "/giris", "EskiHesap").headers["Location"] == "/hesabim"
