# Hafta 06 Birleşik Regresyon Sonuçları

**Proje** Sinema Bilet Rezervasyon Sistemi · Beykoz Üniversitesi · YZM6301

**Doğrulama sorumlusu** Revan Seiidov

**Tarih** 02.12.2026

**Ortam** macOS · Python 3.9.6 · pytest 8.4.2 · geçici SQLite dosyası

**Komut** `python -m pytest -p no:cacheprovider -v`

**Sonuç** 48 PASS, 0 FAIL. Kod kapsamı ölçülmedi. İlk hedefli testte bir gezinti hatası bulundu ve tekrar testte doğrulandı.

| Kontrol | Gereksinim | Beklenen ve gözlenen sonuç |
| --- | --- | --- |
| TC-W06-001a · Katalogdan forma | FR-01–04 | Ana sayfa, film, seans ve koltuk bağlantıları izlenebildi. Geçerli form HTTP 303 döndürdü ve A1 onayı açıldı. |
| TC-W06-001b · Onay yenileme | FR-04 | Onay iki kez okundu. Aynı işlem için ikinci kayıt oluşmadı. |
| TC-W06-001c · Önceden açılmış form | FR-04, NFR-04 | İkinci oturum A1 isteğinde HTTP 409 aldı. Aynı koltuk planına dönülebildi. |
| TC-W06-001d · Geçersiz form oturumu | FR-04, DEF-W06-01 | HTTP 400 korundu. Düzeltmeden sonra bağlantı aynı seansın koltuk planını açtı. |
| TC-W06-001e · Başka koltuk seçimi | FR-04, NFR-04 | İkinci oturum A2'yi ayırdı. Ayrı onay kodu ve iki gerçek test rezervasyonu bulundu; örnek kayıt korundu. |

Bu alt kontroller `test_customer_journey_and_conflict_recovery` içinde tek uçtan uca test olarak yürütülür. Önceki eşzamanlı istek ve SQLite bütünlük testleri de tam regresyon içinde geçti. Ödeme ve kullanıcı iptali test kapsamı dışındadır.

[Pytest çıktısı](../evidence/week-06/pytest-results.txt) · [DEF-W06-01](Defect_Log.md#def-w06-01--form-hatasından-yanlış-sayfaya-dönüş) · [Hafta 05 raporu](Weekly_Progress_Week_05.md)
