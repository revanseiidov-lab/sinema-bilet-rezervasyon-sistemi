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
