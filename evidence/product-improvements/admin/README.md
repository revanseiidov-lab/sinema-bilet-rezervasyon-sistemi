# Yönetici Hesabı ve Rol Denetimi

`create-admin` komutu yerel parola istemiyle ayrı bir yönetici oluşturur. Çakışan kullanıcı adı reddedilir. Kayıt formu yalnızca izleyici hesabı oluşturur.

- Oturumsuz ziyaretçi yönetim panelinden girişe yönlendirilir.
- İzleyici hesabı doğrudan panel adresinde Türkçe HTTP 403 alır.
- Yönetici paneli açabilir. Film, salon, seans ve aktif rezervasyon sayılarını görebilir.
- Eski hesabın parola özeti ve önceki rezervasyonlar SQLite rol geçişi sırasında korundu.

[Pytest çıktısı](pytest-results.txt) · 68 PASS
