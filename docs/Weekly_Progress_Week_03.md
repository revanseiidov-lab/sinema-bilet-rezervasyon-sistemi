# Hafta 03 İlerleme Raporu

**Beykoz Üniversitesi · YZM6301 Yazılım Kalitesi**

**Sinema Bilet Rezervasyon Sistemi**

**Geliştirme ve doğrulama sorumlusu** Revan Seiidov

**Tarih** 25.11.2026

- **DEV #3** `schema.sql` salon, koltuk, seans ve rezervasyon tablolarıyla tamamlandı. `db.py` her bağlantıda ilişkisel denetimleri etkinleştiriyor. Başlatma betiği işlemi tek transaction içinde yürütüyor ve önceki filmleri koruyor.
- **SQA #7** `tests/test_schema.py` ile dokuz şema senaryosu eklendi. Önceki 16 testle birlikte 25 test geçti. Bu çalıştırmada yeni ürün hatası gözlenmedi. Kapsam ölçülmedi.
- **DOC** README, proje tanımı ve test yönergesi güncellendi. Veri modelinin tasarım eki ve yeni test sonuçları hazırlandı.
- **SQA #6** Kanban panosunda #3 Done, #6 ve #7 In Progress durumunda. Hafta 03 görüntüsü kaydedildi ve ilk üç haftanın pano geçmişi arşivlendi.
- **Hafta 04** Örnek salon ve seans verilerini arayüz için hazırla. Film bazlı seans listesi, geçersiz seans davranışı ve boş/dolu koltuk görünümü üzerinde çalış.

[Test raporu](Test_Results_Week_03.md) · [Veri modeli](Data_Model_Week_03.pdf) · [Kanıtlar](../evidence/week-03/)
