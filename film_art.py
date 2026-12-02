"""Kurgusal filmler için yerel afiş dosyaları."""

from pathlib import Path

from flask import current_app


POSTER_NAMES = {
    ("Kıyıdaki Fener", 2021): "kiyidaki-fener.webp",
    ("Son Tren", 2022): "son-tren.webp",
    ("Kâğıttan Kanatlar", 2023): "kagittan-kanatlar.webp",
    ("Mavi Yörünge", 2024): "mavi-yorunge.webp",
    ("Pazar Sabahı", 2025): "pazar-sabahi.webp",
    ("Sessiz Bahçe", 2026): "sessiz-bahce.webp",
}
FEATURED_FILM = ("Kıyıdaki Fener", 2021)


def poster_for(film):
    """Film ve yıl eşleşiyorsa sunulabilir afiş yolunu döndür."""
    name = POSTER_NAMES.get((film["title"], film["release_year"]))
    if name is not None:
        path = Path(current_app.static_folder) / "posters" / name
        if path.is_file():
            return f"posters/{name}"
    return None
