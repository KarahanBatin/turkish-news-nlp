# Hazır Haber Paketi — V1

Etiketleme ekranındaki **+ Paket Yapıştır** düğmesi ile gerçek veya sentetik haberler tek blok halinde veri setine eklenebilir.

## Gerçek haber

```text
[TURKISH_NEWS_NLP_PACKAGE_V1]
TUR: GERCEK
BASLIK: Haber başlığı
KAYNAK: TRT Haber
URL: https://ornek.com/haber
TARIH: 2026-08-24
URETEN:
ANA_KONULAR: Ekonomi & Finans
ILISKILI: Ekonomi & Finans | Siyaset & Kamu
---HABER---
Gerçek haber metni.
---SON---
```

Gerçek pakette `KAYNAK` ve `URL` zorunludur.

## Yapay zekâ tarafından oluşturulmuş haber

```text
[TURKISH_NEWS_NLP_PACKAGE_V1]
TUR: YAPAY_ZEKA
BASLIK: Özgün haber başlığı
KAYNAK: Sentetik
URL:
TARIH: 2026-08-24
URETEN: ChatGPT
ANA_KONULAR: Teknoloji | Ekonomi & Finans
ILISKILI: Teknoloji | Ekonomi & Finans | Bilim
---HABER---
Sentetik haber metni.
---SON---
```

Sentetik haberler `data_origin = synthetic_ai` olarak saklanır ve gerçek test verisinden ayrı tutulabilir.

## Toplu ekleme

Aynı metin kutusuna birden fazla `[TURKISH_NEWS_NLP_PACKAGE_V1]` bloğu arka arkaya yapıştırılabilir.
