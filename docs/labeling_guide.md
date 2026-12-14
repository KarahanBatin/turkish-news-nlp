# Etiketleme Rehberi v1.0

Bu belge `taxonomy_v1.md` ile birlikte kullanılmalıdır.

## 1. Ana kategori (`primary_category`)

Haberin ana sorusu "Bu metin esas olarak ne hakkında?" şeklinde sorulur. Tek bir baskın kategori seçilir.

Örnek:
- "Bir teknoloji şirketi yeni işlemcisini tanıttı." -> `technology`
- "Bir teknoloji şirketi halka arz edildi." -> ana vurgu halka arz ve finansman ise `economy_finance`

## 2. Çoklu etiketler (`labels`)

Haberde anlamlı ve doğrudan ilişkisi bulunan tüm kategoriler eklenir. Ana kategori mutlaka `labels` içinde de bulunmalıdır.

Örnek:

```json
{
  "primary_category": "health",
  "labels": ["health", "technology", "politics_public"]
}
```

## 3. Etiket eklememe kuralı

Bir kategori yalnızca tek bir kelime geçtiği için eklenmez. Konunun haberde gerçek bir anlam taşıması gerekir.

Örnek: "Bakan maçtan sonra takımı kutladı." haberinin odağı maç sonucuysa `sports`; sırf "Bakan" geçti diye otomatik `politics_public` eklenmez.

## 4. Yüzde verilmez

İnsan etiketleyici şunları yazmaz:
- Teknoloji %80
- Ekonomi %60

İnsan yalnızca doğru kategori/etiketleri belirler. Yüzdeler model tarafından daha sonra hesaplanır ve kalibre edilir.

## 5. Belirsizlik

Ana kategori gerçekten seçilemiyorsa kayıt doğrudan eğitim setine sokulmaz. Önce inceleme kuyruğuna alınır. İleride `needs_review` mekanizması eklenebilir.

## 6. Kategori kodları

- `economy_finance` -> Ekonomi & Finans
- `politics_public` -> Siyaset & Kamu
- `sports` -> Spor
- `technology` -> Teknoloji
- `science` -> Bilim
- `health` -> Sağlık
- `education` -> Eğitim
- `culture_arts` -> Kültür & Sanat
- `environment_climate` -> Çevre & İklim

## 7. Veri kalitesi hedefi

Bir eğitim kaydı için:
1. Metin yeterince uzun ve anlamlı olmalı.
2. Haber tekrarı olmamalı.
3. Ana kategori geçerli olmalı.
4. Ana kategori `labels` içinde bulunmalı.
5. Etiketler yalnızca tanımlı 9 kategoriden seçilmeli.
6. Kaynak bilgisi mümkünse tutulmalı.
