# Hafta 07 İç Kalite Denetimi

**Proje** Sinema Bilet Rezervasyon Sistemi · Beykoz Üniversitesi · YZM6301

**Tarih ve sorumlu** 02.12.2026 · Revan Seiidov

**Kapsam** Uygulama kodu, SQLite şeması, SRS ve tasarım izlenebilirliği, testler, GitHub görevleri ve proje kökünden yerel çalıştırma. İncelenen kaynak `2d91644`. Belge tutarlılığı düzeltmesi bu denetimle birlikte kaydedildi.

## Kontrol listesi

| Ölçüt | Sonuç | Kanıt |
| --- | --- | --- |
| Temiz kaynak kopyasında kurulum ve örnek veri | PASS. Mevcut Python 3.9.6 ortamında `pip check` geçti. İki `seed-demo` çalıştırması veriyi çoğaltmadı. | [Temiz kopya kaydı](../evidence/week-07/clean-archive-check.txt) |
| Çalışan sunucuda rezervasyon | PASS. Katalogdan koltuk seçildi ve bir onay kodu gösterildi. SQLite'ta bir yeni kayıt vardı. | [Yerel HTTP kaydı](../evidence/week-07/clean-archive-check.txt) |
| SQLite bütünlüğü ve paralel istek | PASS. `integrity_check` sonucu `ok`, yabancı anahtar ihlali sıfır ve paralel test geçti. | [SQLite ve pytest](../evidence/week-07/) |
| Form doğrulaması ve veri erişimi | PASS. Form belirteci oturumla karşılaştırılıyor. Form belirteci hatası ile geçersiz seçim test edildi. Rezervasyon kodu sorguları parametreli. | [Form testleri](../tests/test_reservation_form.py) · [Veri erişimi](../db.py) |
| SRS, tasarım ve uygulama | PASS. Hafta 02 SRS kimlikleri, veri modeli ve seans tasarımı güncel testlerle eşlendi. Hafta 02 PDF'leri tarihsel sürüm olarak saklanır. | [Eşleme](Quality_Metrics_Week_07.md) · [Tasarım eki](Screening_Seat_Design_Week_04.pdf) |
| Kanban ve değişiklik izi | PASS. Denetim başlangıcında 21 kart görüldü. Regresyon ve hata görevleri #20 ve #21 Done sütununda. | [Kanban](https://github.com/users/revanseiidov-lab/projects/1/views/1) · [Hafta 06 raporu](Test_Results_Week_06.md) |
| README ile ürün durumu | Düzeltildi. Tamamlanmış işlevler ve kalite kanıtları güncel durumla eşlendi. | [README](../README.md) · bulgu AUD-W07-01 |

## Bulgu ve tekrar doğrulama

**AUD-W07-01 · README sürüm tutarsızlığı.** Giriş bölümü işlevleri tamamlanmış olarak gösterirken işlev listesi hâlâ planlanan kapsam olarak işaretlenmişti. Revan Seiidov sorumluluğunda başlıklar ve kanıt bağlantıları, Hafta 07 durumu ve metrik raporuyla eşleştirildi. Son kontrolde README'deki işlevler, gereksinim-test eşlemesi ve mevcut test sonuçları karşılaştırıldı. **Durum: düzeltildi.**

## İnceleme sınırı

Temiz kaynak denetiminde mevcut ve doğrulanmış Python ortamı kullanıldı. Sıfırdan çevrimiçi bağımlılık kurulumu, farklı işletim sistemleri ve üretim güvenliği denetimi bu çalışmanın kapsamı dışındadır. Bu rapor proje içi inceleme kaydıdır.
