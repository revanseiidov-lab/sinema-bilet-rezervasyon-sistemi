# Hata Kayıtları

| Kimlik | Bulgu | Düzeltme ve doğrulama | Durum |
| --- | --- | --- | --- |
| DEF-W02-01 | İç içe iki depo kopyası nedeniyle dış klasörde pytest aynı adlı test modüllerini topladı. | Geliştirme iç kopyada yürütüldü. Proje köküne `testpaths = tests` eklendi. Tam paket toplandı. | Proje kökünde doğrulandı |
| DEF-W02-02 | İlk Hafta 02 çalıştırmasında CLI için bir test başarısız oldu. Flask uygulama bağlamı eksikti. | `with_appcontext` eklendi. CLI testi ve tam paket tekrar çalıştırıldı. | Düzeltildi |

## DEF-W06-01 · Form hatasından yanlış sayfaya dönüş

- **Ortam:** macOS, Python 3.9.6, pytest 8.4.2. Geçici SQLite veritabanı ve Flask test istemcisi.
- **Yeniden üretme:** Bir seansın koltuk formunu açın ve oturum doğrulama alanı olmadan POST gönderin.
- **Beklenen:** HTTP 400 uyarısından aynı seansın koltuk planına dönülebilmeli.
- **Gözlenen:** HTTP 400 doğruydu, ancak bağlantı film kataloğuna dönüyordu. Kullanıcı aynı seansı tekrar bulmak zorunda kalıyordu.
- **Önem:** Düşük. Rezervasyon oluşturulmadı; hata yalnızca gezinmeyi etkiledi.
- **Düzeltme:** Form hatası sayfasına rota üzerinden seans kimliği verildi ve bağlantı aynı koltuk planına yönlendirildi.
- **Tekrar test:** `test_customer_journey_and_conflict_recovery` düzeltme öncesi ilgili bağlantı kontrolünde FAIL, düzeltme sonrası PASS. Tam regresyon 48 PASS. [Pytest çıktısı](../evidence/week-06/pytest-results.txt)
- **Durum:** Düzeltildi ve doğrulandı.
