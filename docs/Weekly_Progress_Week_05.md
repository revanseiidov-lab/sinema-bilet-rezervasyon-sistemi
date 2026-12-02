# Hafta 05 Rezervasyon ve Doğrulama Raporu

**Beykoz Üniversitesi · YZM6301 Yazılım Kalitesi**

**Proje** Sinema Bilet Rezervasyon Sistemi

**Geliştirme ve doğrulama sorumlusu** Revan Seiidov

**Tarih** 02.12.2026

## Uygulama

- **#13 Koltuk seçimi ve form.** Müsait koltuk formu açar. Sunucu koltuğun seçilen salona ait olduğunu, koltuğun durumunu ve formun oturum doğrulamasını kontrol eder.
- **#18 Kayıt ve onay kodu.** Geçerli POST isteği SQLite kaydı oluşturur ve HTTP 303 ile onay sayfasına yönlendirir. Onay sayfası kodu, seansı ve koltuğu veritabanından okur. Sayfanın yenilenmesi yeni kayıt oluşturmaz.
- **#19 Çakışma yönetimi.** Aynı seans ve koltuk için SQLite yalnızca bir aktif kayıt kabul eder. Çakışmada HTTP 409 ve başka bir koltuk seçme mesajı gösterilir.

## Doğrulama

**Ortam** macOS · Python 3.9.6 · pytest 8.4.2

**Komut** `python -m pytest -p no:cacheprovider -v`

**Sonuç** 47 PASS, 0 FAIL. Kod kapsamı ölçülmedi.

| Senaryo | Gözlenen sonuç |
| --- | --- |
| Geçerli form ve yeni uygulama bağlantısı | HTTP 303; kod, seans ve A1 koltuğu SQLite'tan tekrar okundu |
| Eksik, geçersiz veya başka salona ait koltuk | HTTP 400 ve Türkçe uyarı |
| Geçersiz form doğrulaması | HTTP 400; yeni rezervasyon oluşmadı |
| Dolu koltuk ve eşzamanlı iki istek | Bir HTTP 303 ve bir HTTP 409; aynı yer için tek aktif kayıt |
| Rastgele kod çakışması | Yeni kod oluşturuldu; ikinci koltuk kaydedildi |
| Bilinmeyen seans veya rezervasyon | HTTP 404 ve Türkçe mesaj |

Eşzamanlı istek testi ayrıca beş kez çalıştırıldı ve her seferinde geçti. Çalışan yerel Flask uygulamasında örnek seans için A1 seçildi, onay kodu görüldü ve salon planına dönünce A1 dolu olarak işaretlendi. Tarayıcı gösterimi geçici ve kurgusal veri kullanır. Ödeme ve kullanıcıya dönük iptal işlemi bu sürümün kapsamı dışındadır.

[Test çıktısı](../evidence/week-05/pytest-results.txt) · [Onay ekranı](../evidence/week-05/rezervasyon-onayi.jpg) · [Rezervasyon sonrası salon](../evidence/week-05/rezervasyon-sonrasi-koltuk.jpg)
