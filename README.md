# Sinema Bilet Rezervasyon Sistemi

**Ders:** YZM6301 — Yazılım Kalitesi  
**Üniversite:** Beykoz Üniversitesi  
**İsimler:** Revan Seiidov, Fadıl Sebbağ  
**Geliştirme sorumlusu:** Revan Seiidov  
**Durum:** Final sürümü: Hesaplar, kişisel rezervasyonlar ve yönetici işlemleri.

## Proje Hakkında
Bu proje, kullanıcıların filmleri ve seansları görüntüleyebileceği, uygun koltukları seçebileceği ve rezervasyon oluşturabileceği küçük ölçekli bir web uygulaması prototipidir.

**Teknolojiler:** Python, Flask, SQLite, HTML, CSS, pytest.

## Proje Takibi
- [8 haftalık Kanban panosu (GitHub Projects)](https://github.com/users/revanseiidov-lab/projects/1/views/1)
- [DEV / DOC / SQA iş listesi (GitHub Issues)](https://github.com/revanseiidov-lab/sinema-bilet-rezervasyon-sistemi/issues)
- [Proje tanım belgesi](docs/Project_Definition.txt)
- [Kanban ve haftalık teslim yönergesi](docs/Kanban_Haftalik_Takip.md)

## Doğrulanan Temel Fonksiyonlar
1. Film listesi
2. Seans listesi
3. Koltuk durumlarını görüntüleme
4. Rezervasyon oluşturma ve onay kodu üretme
5. Aynı seans ve koltuk için birden fazla aktif rezervasyonu engelleme

Bu işlevlerin doğrulama kanıtları [final test raporunda](docs/Test_Results_Doc.pdf) yer alır.

## Kurulum ve Çalıştırma (macOS / Linux)

Python 3.9 veya üzeri ve Git gereklidir.

```bash
git clone https://github.com/revanseiidov-lab/sinema-bilet-rezervasyon-sistemi.git
cd sinema-bilet-rezervasyon-sistemi
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m flask --app app seed-demo
python3 -m flask --app app run
```

Tarayıcıda http://127.0.0.1:5000 adresini açın ve **Filmleri Gör** bağlantısını seçin. Başlangıç komutu altı kurgusal film ekler. Yeniden çalıştırıldığında mevcut kayıtları değiştirmez veya çoğaltmaz. Yerel veritabanı `instance/cinema.sqlite3` dosyasında tutulur. Sunucuyu durdurmak için terminalde Control+C tuşlarına basın.

Testleri çalıştırmak için:

```bash
python3 -m pytest -v
```

**Hafta 01 doğrulaması:** 05.11.2026 tarihinde macOS / Python 3.9.6 / pytest 8.4.2 ortamında iki test başarıyla çalıştırıldı (2 PASS, 0 FAIL). Bu sonuç sadece başlangıç ana sayfasını kapsar.

- [Hafta 01 test raporu](docs/Test_Results_Week_01.md)
- [Hafta 01 ekran görüntüleri](evidence/week-01/)

Mevcut Hafta 02 veritabanını silmeden güncellemek için `python3 -m flask --app app init-db` komutunu tekrar çalıştırın. Komut eksik tabloları ekler ve mevcut film kayıtlarını korur.

## Seans ve Koltuk Gösterimi

Geliştirme ortamında kurgusal seansları ve koltukları yüklemek için `python3 -m flask --app app seed-demo` çalıştırın. Bu komut şemayı da hazırlar. Altı film, yedi seans, bir örnek salon, 18 koltuk ve Kıyıdaki Fener filminin 19.00 seansında örnek bir dolu koltuk (B3) sağlar. Komut tekrar çalıştırılabilir; mevcut kayıtlar güncellenmez. Örnek seanslar İstanbul saatine göre yarından başlar. Tarih seçmek için `seed-demo --start-date YYYY-AA-GG` kullanın. Farklı bir başlangıçta yeni örnek seanslar eklenir, önceki seanslar korunur.

Ana sayfada **Filmleri Gör**, film kartında **Seansları Gör**, seans kartında **Koltukları Gör** bağlantısını kullanın. Koltuk durumu seçilen seansın aktif rezervasyonlarına göre hesaplanır.

## Rezervasyon Akışı

Koltuk planında **Müsait** bir yer seçin. Giriş veya kayıt sonrasında seçtiğiniz koltuğa dönersiniz. **Rezervasyonu Onayla** düğmesine basın. Onay ekranında rezervasyon kodu, film, seans ve koltuk gösterilir. Yeni rezervasyon SQLite dosyasına kaydedilir. Aynı seans ve koltuk için iki aktif kayıt oluşturulamaz. Yeni kayıt oturumdaki hesaba bağlanır. **Hesabım → Rezervasyonlarım** sayfasında aktif ve iptal edilmiş kayıtları görebilirsiniz. Başlamamış seanstaki kendi aktif rezervasyonunuzu iptal ettiğinizde koltuk yeniden açılır.

Yerel geliştirmede form doğrulaması için Flask başlatılırken bir oturum anahtarı üretilir. Birden çok süreç kullanılan kurulumda tüm süreçlere aynı gizli `CINEMA_SECRET_KEY` ortam değişkeni verilmelidir.

## Mevcut Proje Yapısı

```text
app.py
db.py
demo.py
schema.sql
static/style.css
templates/
tests/
docs/
evidence/week-01/
requirements.txt
README.md
```

Hafta 02 için [ilerleme raporu](docs/Weekly_Progress_Week_02.md), [test raporu](docs/Test_Results_Week_02.md) ve [kanıtlar](evidence/week-02/) mevcuttur.

Hafta 03 için [ilerleme raporu](docs/Weekly_Progress_Week_03.md), [test raporu](docs/Test_Results_Week_03.md), [veri modeli](docs/Data_Model_Week_03.pdf) ve [kanıtlar](evidence/week-03/) mevcuttur.

Hafta 04 için [ilerleme raporu](docs/Weekly_Progress_Week_04.md), [test raporu](docs/Test_Results_Week_04.md), [tasarım eki](docs/Screening_Seat_Design_Week_04.pdf) ve [kanıtlar](evidence/week-04/) mevcuttur.

Hafta 05 için [test ve ilerleme raporu](docs/Weekly_Progress_Week_05.md) ve [doğrulama kanıtları](evidence/week-05/) mevcuttur.

Hafta 06 için [birleşik regresyon raporu](docs/Test_Results_Week_06.md) ve [kanıtlar](evidence/week-06/) mevcuttur.

Hafta 07 için [kalite metrikleri](docs/Quality_Metrics_Week_07.md), [iç denetim](docs/Quality_Audit_Week_07.md) ve [doğrulama kanıtları](evidence/week-07/) mevcuttur.

## SQA İlkesi
Test, hata, inceleme ve metrik sonuçları yürütülen kontrollerin kanıtlarına dayanır. Haftalık Kanban ekran görüntüleri korunur.

## Ürün İyileştirmeleri

Ana sayfa öne çıkan filmi ve seans bağlantısını sunar. Film kataloğunda altı kurgusal filme özgün afiş eklendi. Görseller yerel WebP dosyalarıdır. Afişi olmayan film, film bilgilerini ve seans bağlantısını korur.

[Ürün Kanban panosu](https://github.com/users/revanseiidov-lab/projects/1/views/2) · [Görsel üretim kaydı](docs/Film_Artwork.md) · [Arayüz ve test kanıtları](evidence/product-improvements/home-catalog/)

Katalogda film adı ve tür birlikte filtrelenebilir. Film başlıkları, özet ve seans bağlantısını içeren ayrıntı sayfasını açar. [Katalog gezinme kanıtları](evidence/product-improvements/catalog-navigation/)

### Kullanıcı Hesabı

**Giriş Yap** bağlantısından giriş ekranı, **Hesap Oluştur** bağlantısından kayıt ekranı açılır. Hesap için kullanıcı adı ve parola yeterlidir. Kayıt sonrası giriş yapın. **Hesabım** ekranından çıkış yapılır.

Daha önce kurulmuş SQLite dosyasında `python3 -m flask --app app init-db` komutunu yeniden çalıştırın. Bu adım hesap tablosunu ve rezervasyon sahibi alanını hazırlar. Önceki filmler ve misafir rezervasyonları korunur. Eski misafir kayıtları hesaplara otomatik bağlanmaz. Parolalar tuzlu PBKDF2-HMAC-SHA256 özeti olarak saklanır. HTTPS üzerinden çalışan bir kurulumda `CINEMA_SECURE_COOKIE=1` seçeneği oturum çerezini HTTPS ile sınırlar.

[Hesap ekranları ve test kanıtları](evidence/product-improvements/accounts/)

### Yönetici Hesabı

Yönetici hesabı yerel terminalden `python3 -m flask --app app create-admin KULLANICI_ADI` komutuyla oluşturulur. Parola gizli olarak iki kez istenir. Komut mevcut bir hesabın üzerine yazmaz. Kayıt ekranı yalnızca izleyici hesabı oluşturur.

Yönetici girişten sonra **Yönetim → Rezervasyonlar** sekmesini açabilir. Film, kullanıcı adı, salon, koltuk veya onay koduyla arayabilir, aktif ve iptal edilmiş kayıtları filtreleyebilir. Başlamamış bir seans için **Rezervasyonu İptal Et** bölümüne gerekçe yazıp işlemi onaylayabilir. Koltuk yeniden açılır. İptal eden hesap, zaman ve gerekçe kayda eklenir. İptal gerekçesi izleyicinin hesabında görünür. Mevcut veritabanında `init-db` komutunu yeniden çalıştırın. Bu işlem geçmiş kayıtları korur.

[Yönetici doğrulaması ve ekran görüntüleri](evidence/admin-release/) · [İç inceleme](docs/Final_Inceleme.md)
