# Final kalite incelemesi

**Beykoz Üniversitesi · YZM6301 · Perde**
**Sorumlu** Revan Seiidov
**Tarih** 24.12.2026

| Kontrol | Sonuç |
| --- | --- |
| Python 3.9.6 / pytest 8.4.2 | 69/69 başarılı, %100 |
| Paralel yer ayırma | Bir HTTP 303 ve bir HTTP 409, tek aktif kayıt |
| Hesap sınırı | İkinci hesap ilk hesabın onayını görüntüleyemedi ve rezervasyonunu iptal edemedi |
| Veri geçişi | Önceki misafir kaydı korundu ve yabancı anahtar denetimi ihlal bulmadı |
| Masaüstü tarayıcı | Seans, kayıt, giriş, seçime dönüş, onay ve kişisel liste doğrulandı |
| 390 CSS piksel | Yatay taşma yok. İptal düğmesinde görünür klavye odağı ve Enter ile iptal doğrulandı. |
| İptal sonrası | A1 koltuğu yeniden seçilebilir oldu |

[Otomatik test çıktısı](../evidence/final/pytest-results.txt) · [Masaüstü liste](../evidence/final/rezervasyonlarim-masaustu.jpg) · [Mobil iptal](../evidence/final/iptal-mobil.jpg) · [Entegrasyon senaryosu](../tests/test_booking_journey.py)

Geçme oranı geçen test sayısının çalıştırılan test sayısına oranıdır. Kod kapsamı, yük ve harici sertifikasyon ölçülmedi. Mobil kontrol tarayıcıda dar ekran genişliğiyle yapıldı. [Önceki metrikler](Quality_Metrics_Week_07.md)

İç incelemede kayıt sahipliğinin oturumdan alındığı ve iptal yetkisi, seans saati ile durumun tek SQLite güncellemesinde denetlendiği görüldü. Eski kayıtlar korunur. Sabit örnek tarihler demo akışını engellediğinden yeni deneme seansları İstanbul saatine göre yarından başlatıldı. [Hata günlüğü](Defect_Log.md)

## Yönetim ve arayüz güncellemesi

Son çalıştırmada Python 3.9.6 ve pytest 8.4.2 ile **71/71** test başarılı (%100). Önceki 69 testlik çalıştırma yukarıda korunur.

- Yönetici listesi ve POST iptal işlemi izleyicilere kapalı. Form belirteci, gerekçe, aktif durum ve gelecekteki seans koşulları doğrulandı.
- Otomatik testte yönetici iptaliyle boşalan koltuk yeniden ayrıldı. Yinelenen işlem önceki gerekçeyi değiştirmedi. Önceki veritabanı kayıtları korundu.
- Masaüstünde kullanıcı araması, 390 CSS pikselde gerekçeli iptal ve iptal geçmişi tarayıcıda doğrulandı. Koltuk planında A1 tekrar müsait göründü.
- Yerel ana veritabanına bağlı 5050 ve 5063 adreslerinde yönetim listesi HTTP 200 döndürdü.

[Pytest](../evidence/admin-release/pytest-results.txt) · [Masaüstü yönetim](../evidence/admin-release/yonetim-masaustu.jpg) · [Mobil iptal](../evidence/admin-release/yonetim-iptal-mobil.jpg) · [Güncel koltuk planı](../evidence/admin-release/koltuk-plani.jpg)
