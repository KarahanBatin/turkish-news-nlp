TURKISH NEWS NLP
Kategori Taksonomisi
Sürüm: 1.0


AMAÇ

Türkçe haberlerin ana temasını, tema dağılımını ve farklı
konularla ilişki seviyelerini belirlemek.


==================================================
1. EKONOMİ & FİNANS
==================================================

İçerik:
- Ekonomi
- Finans
- Borsa
- Döviz
- Faiz
- Enflasyon
- Bankacılık
- Şirket finansalları
- Yatırım
- Ticaret
- İhracat / ithalat
- Kripto para
- Vergi
- İş dünyası

Örnek:
"Merkez Bankası politika faizini değiştirmedi."


==================================================
2. SİYASET & KAMU
==================================================

İçerik:
- Hükümet
- Bakanlıklar
- Meclis
- Seçimler
- Siyasi partiler
- Kamu politikaları
- Devlet kararları
- Diplomasi
- Uluslararası siyasi ilişkiler
- Yasalar ve düzenlemeler

Örnek:
"Mecliste yeni kanun teklifi görüşülmeye başladı."


==================================================
3. SPOR
==================================================

İçerik:
- Futbol
- Basketbol
- Voleybol
- Motor sporları
- Tenis
- Transferler
- Spor kulüpleri
- Spor organizasyonları
- Sporcular

Örnek:
"Galatasaray yeni transferini açıkladı."


==================================================
4. TEKNOLOJİ
==================================================

İçerik:
- Yapay zekâ
- Yazılım
- Donanım
- Bilgisayar
- Akıllı telefon
- İnternet
- Siber güvenlik
- Robotik
- Teknoloji şirketleri
- Dijital platformlar
- Veri merkezleri
- Yarı iletkenler

Örnek:
"Yeni yapay zekâ modeli kullanıma sunuldu."


==================================================
5. BİLİM
==================================================

İçerik:
- Bilimsel araştırmalar
- Fizik
- Kimya
- Biyoloji
- Astronomi
- Uzay araştırmaları
- Akademik keşifler
- Arkeoloji
- Bilimsel çalışmalar

Örnek:
"Gök bilimciler yeni bir gezegen keşfetti."


==================================================
6. SAĞLIK
==================================================

İçerik:
- Hastalıklar
- Tedaviler
- İlaçlar
- Hastaneler
- Sağlık araştırmaları
- Halk sağlığı
- Sağlık sistemi
- Tıbbi teknolojiler

Örnek:
"Yeni tedavi yöntemi klinik çalışmalarda başarılı oldu."


==================================================
7. EĞİTİM
==================================================

İçerik:
- Okullar
- Üniversiteler
- Öğrenciler
- Öğretmenler
- Sınavlar
- Eğitim politikaları
- Akademik eğitim
- Burslar

Örnek:
"Üniversite yerleştirme sonuçları açıklandı."


==================================================
8. KÜLTÜR & SANAT
==================================================

İçerik:
- Sinema
- Diziler
- Müzik
- Tiyatro
- Edebiyat
- Sanat
- Sergiler
- Festivaller
- Kültürel etkinlikler

Örnek:
"Film festivali İstanbul'da başladı."


==================================================
9. ÇEVRE & İKLİM
==================================================

İçerik:
- İklim değişikliği
- Çevre
- Ormanlar
- Kuraklık
- Su kaynakları
- Kirlilik
- Doğal yaşam
- Yenilenebilir enerji
- Çevre politikaları

Örnek:
"Kuraklık nedeniyle baraj seviyeleri düştü."


==================================================
TEMEL SINIFLANDIRMA KURALLARI
==================================================

Her haber yalnızca tek kategoriye zorlanmayacaktır.

Her haber için üç ayrı çıktı üretilecektir.


1. ANA TEMA

Haberin en baskın konusu.

Örnek:

Ana Tema:
Teknoloji


2. TEMA DAĞILIMI

Haberin içerik açısından kategorilere dağılımıdır.

Bütün değerlerin toplamı %100 olacaktır.

Örnek:

Teknoloji          %55
Ekonomi & Finans   %25
Bilim              %12
Siyaset & Kamu      %5
Sağlık              %3

TOPLAM             %100


3. İLİŞKİ SKORU

Her kategori bağımsız şekilde 0-100 arasında
değerlendirilecektir.

Bu değerlerin toplamının %100 olması gerekmez.

Örnek:

Teknoloji          %94
Ekonomi & Finans   %81
Bilim              %68
Siyaset & Kamu     %37
Sağlık             %15


==================================================
ÖNEMLİ KURAL
==================================================

Bir haber birden fazla konuyla ilişkili olabilir.

Örneğin:

"Sağlık Bakanlığı hastanelerde kullanılacak yerli
yapay zekâ sistemini tanıttı."

Ana Tema:
Sağlık

Tema Dağılımı:
Sağlık             %55
Teknoloji          %30
Siyaset & Kamu     %10
Bilim               %5

İlişki Skorları:
Sağlık             %94
Teknoloji          %88
Siyaset & Kamu     %62
Bilim              %48


==================================================
KATEGORİ OLMAYAN BİLGİLER
==================================================

Aşağıdakiler kategori yapılmayacaktır:

- Türkiye
- ABD
- Almanya
- İstanbul
- Ankara
- Microsoft
- Apple
- Galatasaray
- TCMB

Bunlar daha sonra:

- Ülke
- Şehir
- Kişi
- Şirket
- Kurum
- Organizasyon

gibi varlıklar olarak ayrıca çıkarılacaktır.


==================================================
BELİRSİZ HABERLER
==================================================

Model yeterince emin değilse bir kategoriyi zorla
ana tema olarak seçmeyecektir.

Örnek:

Ekonomi       %34
Teknoloji     %32
Siyaset       %29

Sonuç:

Ana Tema:
BELİRSİZ

Bu eşik model geliştirme aşamasında deneysel olarak
belirlenecektir.