# Hafta 03 Test Sonuçları

**Tarih** 25.11.2026

**Ortam** macOS · Python 3.9.6 · pytest 8.4.2

**Komut** `../.venv/bin/python -m pytest -p no:cacheprovider -v`

**Sonuç** 25 PASS, 0 FAIL. Önceki 16 test ve 9 yeni şema testi yürütüldü. Test geçme oranı 25/25 = %100. Kod kapsamı ölçülmedi.

| Kimlik | Beklenen sonuç | Gözlenen sonuç |
| --- | --- | --- |
| TC-W03-001 | Beş tablo ve etkin yabancı anahtarlar | Beş tablo, yabancı anahtarlar etkin, bütünlük kontrolü başarılı |
| TC-W03-002 | Tekrarlı yükseltmede eski kayıt ve kimliği korunur | Kimlik ve açıklama korundu, altı film ve HTTP 200 doğrulandı |
| TC-W03-003 | Başlangıç verisi hatasında işlem geri alınır | IntegrityError sonrası veritabanında tablo oluşmadı |
| TC-W03-004 | Geçersiz film kimliği ile seans eklenemez | Yabancı anahtar ihlali |
| TC-W03-005 | Aynı salonda aynı sıra ve numara yinelenemez | Benzersizlik ihlali |
| TC-W03-006 | Başka salondaki koltuğa rezervasyon eklenemez | Yabancı anahtar ihlali |
| TC-W03-007 | Aynı onay kodu ikinci kez kullanılamaz | Benzersizlik ihlali |
| TC-W03-008 | Ayrı bağlantı aynı aktif yeri alamaz, farklı yer alabilir | İkinci aktif kayıt reddedildi, farklı koltuk kaydedildi |
| TC-W03-009 | İptal durumundaki eski kayıt koltuğu bloke etmez | İptal kaydı korundu ve yeni aktif kayıt eklendi |

Dokuz senaryonun tümü PASS. FR-01 ve FR-06 için katalog ve depolama regresyonu, NFR-01 için ilişkisel kurallar ve NFR-04 için SQLite düzeyinde aktif kayıt kısıtı doğrulandı. İki bağlantı ardışık test edildi. Eşzamanlı HTTP istekleri, kullanıcıya dönük rezervasyon ve iptal akışları henüz test kapsamına alınmadı.

[Pytest çıktısı](../evidence/week-03/pytest-results.txt) · [SQLite ve HTTP doğrulaması](../evidence/week-03/sqlite-http-check.txt) · [Önceki hafta](Test_Results_Week_02.md)
