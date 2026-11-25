# Hafta 04 Test Sonuçları

**Tarih** 25.11.2026

**Ortam** macOS · Python 3.9.6 · pytest 8.4.2

**Komut** `../.venv/bin/python -m pytest -p no:cacheprovider -v`

**Sonuç** 36 PASS, 0 FAIL. Önceki 25 test ile 11 yeni durum birlikte çalıştırıldı. Kod kapsamı ölçülmedi.

| Kimlik | Beklenen ve gözlenen sonuç | Sayı |
| --- | --- | ---: |
| TC-W04-001 | Örnek kurulum tekrar çalışır; 7 seans, 18 koltuk ve iptal edilmiş örnek kayıt korunur. | 1 PASS |
| TC-W04-002 | Film kartı doğru seanslara bağlanır; sıralama, tarih, fiyat ve salon görünür. | 1 PASS |
| TC-W04-003 | Seans bulunmadığında Türkçe boş liste mesajı görüntülenir. | 1 PASS |
| TC-W04-004 | B3 aktif kayıtta doludur. Farklı seansta ve iptal sonrası müsaittir. | 1 PASS |
| TC-W04-005 | Koltuksuz salonda Türkçe boş durum mesajı görüntülenir. | 1 PASS |
| TC-W04-006a–d | Bilinmeyen ve geçersiz kimlikler Türkçe HTTP 404 döndürür. | 4 PASS |
| TC-W04-007a–b | Veritabanı okunamadığında iki rota da ayrıntısız Türkçe HTTP 503 döndürür. | 2 PASS |

FR-02 ve FR-03 doğrulandı, FR-01 için regresyon testleri geçti. Çalışan Flask uygulamasında gerçek gezinme akışı izlendi. Kıyıdaki Fener filminin 19.00 ve 21.00 seansları görüldü. 19.00 seansında B3 dolu ve 17 yer müsaitti. Bu çalışma rezervasyon oluşturma, iptal ekranı veya ödeme akışlarını içermez.

[Pytest çıktısı](../evidence/week-04/pytest-results.txt) · [Seans ekranı](../evidence/week-04/seanslar-week-04.jpg) · [Koltuk ekranı](../evidence/week-04/koltuklar-week-04.jpg)
