# Hesap Kaydı ve Oturum

**Kapsam** GitHub #30 ve #31

- [Giriş ekranı](giris.jpg) · [Mobil kayıt](kayit-mobil.jpg) · [Hesap ekranı](hesabim.jpg)
- [Pytest çıktısı](pytest-results.txt) · 65 PASS

Geçici veritabanı kullanan yerel Flask sitesinde kayıt, yanlış parola, doğru giriş, korumalı hesap ve çıkış doğrulandı. Çıkıştan sonra `/hesabim` yeniden giriş ekranına yönlendirdi. 390 piksel mobil kayıt görünümünde yatay taşma görülmedi. Otomatik testler farklı tuzlarla saklanan parola özetlerini, yinelenen kullanıcı adını, oturum belirteci denetimini ve `init-db` sonrasında mevcut filmlerin ve rezervasyonların aynen korunmasını doğruladı.
