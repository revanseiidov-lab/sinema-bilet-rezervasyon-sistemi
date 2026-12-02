# Hafta 07 Yazılım Kalite Metrikleri

**Proje** Sinema Bilet Rezervasyon Sistemi · Beykoz Üniversitesi · YZM6301

**Sorumlu** Revan Seiidov

**Ölçüm tarihi** 02.12.2026

## Test geçme oranı

Geçen test sayısı ÷ yürütülen test sayısı × 100. Her satır haftanın belgelenmiş son tam çalıştırmasıdır. Aynı test farklı haftalarda tekrar çalıştırılabildiğinden satırlar birleştirilmez.

| Hafta | Geçen / yürütülen | Oran | Kaynak |
| --- | ---: | ---: | --- |
| 01 | 2 / 2 | %100 | [Test raporu](Test_Results_Week_01.md) |
| 02 | 16 / 16 | %100 | [Pytest](../evidence/week-02/pytest-results.txt) |
| 03 | 25 / 25 | %100 | [Pytest](../evidence/week-03/pytest-results.txt) |
| 04 | 36 / 36 | %100 | [Pytest](../evidence/week-04/pytest-results.txt) |
| 05 | 47 / 47 | %100 | [Pytest](../evidence/week-05/pytest-results.txt) |
| 06 | 48 / 48 | %100 | [Pytest](../evidence/week-06/pytest-results.txt) |
| 07 | 48 / 48 | %100 | [Temiz kopyadan pytest](../evidence/week-07/pytest-results.txt) |

## Gereksinim ve test eşlemesi

Geçerli bir otomatik testle eşlenen gereksinim sayısı ÷ bu incelemede doğrulanması planlanan gereksinim sayısı × 100. Payda, sürüm 0.2 SRS içindeki dokuz kimliktir. Hafta 07 sonucu **9/9 (%100)**. Her satırda örnek eşleşme verilir. [SRS](Requirement_Spec_Doc.pdf) · [Hafta 07 tam test çıktısı](../evidence/week-07/pytest-results.txt)

| Kimlik | Ölçülen davranış | Otomatik test |
| --- | --- | --- |
| FR-01 | SQLite katalog alanları ve boş liste | `test_movies_page_reads_database`, `test_empty_catalog` |
| FR-02 | Filme ait sıralı seanslar, tarih, saat, salon ve fiyat | `test_catalog_links_to_its_ordered_screenings` |
| FR-03 | Seansa göre boş/dolu durum ve geçersiz seans | `test_seat_status_depends_on_screening_and_active_booking`, `test_unknown_or_invalid_ids_return_turkish_404` |
| FR-04 | Kalıcı rezervasyon ve benzersiz onay kodu | `test_available_seat_form_persists_booking_and_opens_confirmation`, `test_code_collision_retries_for_another_seat` |
| FR-06 | Tekrarlı SQLite başlangıcında mevcut kayıtların korunması | `test_reinitialization_preserves_existing_movies`, `test_init_preserves_existing_catalog` |
| NFR-01 | Film alan kısıtları ve ilişkisel bütünlük | `test_invalid_movie_is_rejected`, `test_init_creates_all_tables_and_enables_foreign_keys` |
| NFR-02 | Türkçe arayüz ve teknik ayrıntısız 503 | `test_home_contains_project_name`, `test_unavailable_catalog_hides_sqlite_details`, `test_read_errors_return_generic_503` |
| NFR-03 | Python 3.9.6 ve geçici veritabanıyla çalıştırma | `test_customer_journey_and_conflict_recovery` ve [temiz kopya kontrolü](../evidence/week-07/clean-archive-check.txt) |
| NFR-04 | Aynı yer için iki paralel istekten tek aktif rezervasyon | `test_parallel_requests_book_only_once` |

Kod satırı/dal kapsamı ve performans ölçülmedi. Bu metrikler için sayısal sonuç verilmez.

## Hata kapatma oranı

Kapanışı yeniden doğrulanmış kayıt ÷ hata günlüğündeki kayıt × 100. Hafta 01–07 kaynağı üç kayıttır. DEF-W02-01 proje kökünde doğrulanan çalışma ortamı sorunuydu. DEF-W02-02 ve DEF-W06-01 düzeltildi. Bu kapsamda **3/3 (%100)**. İç denetimdeki belge bulguları ayrı izlenir. [Hata günlüğü](Defect_Log.md) · [İç denetim](Quality_Audit_Week_07.md)
