# Perde · Final sürüm notları

- Film afişleri, başlık ve tür filtresi, film ayrıntısı ve seans listesi.
- Hesap açma, giriş, çıkış ve kişisel rezervasyon listesi.
- Oturuma bağlı rezervasyon, onay kodu ve iptal sonrası koltuğun yeniden açılması.
- Yönetim alanında kullanıcı, film, seans, salon ve koltuk bilgileriyle arama ve durum filtresi. Yönetici iptal gerekçesi, işlem zamanı ve hesap kaydedilir.
- Seans, koltuk seçimi, doğrulama ve hesap akışlarında ortak gezinme ve düğme görünümü.
- Gerçek ödeme, e-posta bildirimi ve yönetim panelinden film düzenleme kapsam dışıdır.

## Çalıştırma

Python 3.9 veya üzeri kullanın. Sanal ortamda bağımlılıkları requirements.txt dosyasından yükleyin. Örnek seansları Flask seed-demo komutuyla hazırlayıp Flask run komutuyla başlatın. Ayrıntılı komutlar README dosyasındadır. Mevcut veritabanını yükseltmek için init-db komutunu yeniden çalıştırın.

## Canlı gösterim

Ana sayfadan Seanslara Bak bağlantısını açın. Koltuk seçin, hesap açın ve giriş yapın. Döndüğünüz ekranda rezervasyonu onaylayın. Rezervasyonlarım sayfasında iptali onaylayın. Koltuk planına dönerek yerin yeniden müsait olduğunu gösterin.

[Final incelemesi](Final_Inceleme.md) · [Kanban](https://github.com/users/revanseiidov-lab/projects/1/views/1)
