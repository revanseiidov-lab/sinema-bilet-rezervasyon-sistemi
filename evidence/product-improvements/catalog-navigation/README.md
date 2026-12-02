# Katalog Araması ve Film Ayrıntısı

**Kapsam** GitHub #28 ve #29

- [Arama ve tür filtresi](katalog-arama.jpg) · [Film ayrıntısı](film-ayrintisi.jpg) · [Mobil ayrıntı](film-ayrintisi-mobil.jpg)
- [Pytest çıktısı](pytest-results.txt) · 55 PASS

Yerel Flask uygulamasında `kagittan` ve Animasyon birlikte tek film döndürdü. Tür Drama ile değiştirildiğinde boş sonuç, filtreler temizlendiğinde altı film görüldü. Mavi Yörünge ayrıntısındaki bağlantı aynı filmin seanslarını açtı. Katalog ve film ayrıntısında 390 piksel görünümde yatay taşma gözlenmedi. Geçersiz film kimliği için HTTP 404, afişsiz film için yer tutucu otomatik testlerle doğrulandı.
