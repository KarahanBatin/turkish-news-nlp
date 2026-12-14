# Veri Kaynakları - Kendi Veri Setimiz

## Karar

Projenin ana eğitim verisi hazır bir sınıflandırma veri setinden alınmayacaktır. Haberleri kendi toplama altyapımızla toplayıp kendi taksonomimize göre insan kontrollü etiketleyeceğiz.

## Başlangıç kaynağı: TRT Haber RSS

TRT Haber resmi "Sitene Ekle" sayfasında kategori RSS akışları yayınlamaktadır. İlk teknik doğrulama için bu akışlardan yararlanıyoruz.

`config/rss_sources.json` içinde şu akışlar hazırdır:

- Ekonomi
- Spor
- Sağlık
- Eğitim
- Kültür-Sanat
- Bilim-Teknoloji
- Gündem
- Türkiye
- Dünya
- Yaşam

Kaynak kategorisi yalnızca öneridir. `gündem`, `dünya`, `yaşam` ve `bilim-teknoloji` gibi bölümler bizim kategorilerimize otomatik eşlenmez.

## Neden tek kaynak yeterli değil?

Tek kaynakla eğitilen model, konu yerine o yayın kuruluşunun yazım biçimini öğrenebilir. Bu nedenle altyapı doğrulandıktan sonra farklı yayın kuruluşlarından ek RSS/kullanımına izin verilen kaynaklar eklenecektir.

## Ham veri dağıtımı

Ham haber içerikleri GitHub'a konulmaz. Yerel `data/raw/` klasöründe tutulur. Proje deposu veri toplama kodunu, etiketleme şemasını, istatistikleri ve küçük yapay/izinli örnekleri içerir.
