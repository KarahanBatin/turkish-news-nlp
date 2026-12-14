# Changelog

## v2.8

- Sentetik veri formatı üç alana indirildi: `text`, `main_topics`, `labels`.
- `title` ve `content` sentetik dosyadan kaldırıldı.
- 80–180 kelime zorunluluğu kaldırıldı; kısa metinler yalnızca uyarı.
- UTF-8 BOM desteği eklendi.
- Dokuz ana kategori dışındaki etiketler hata olmaya devam ediyor.
- Tam tekrar ve yakın benzerlik kontrolü `text` üzerinden yapılıyor.
- Büyük sentetik dosyalarda yakın benzerlik kontrolü daha verimli hale getirildi.
- Eğitim çıktısı `id + text + main_topics + labels` biçimine geçirildi.
- Gerçek RSS haberlerinin `title + content` alanları yalnızca işlenmiş çıktıda `text` olarak birleştiriliyor.
- Güncelleme paketi hiçbir kullanıcı veri dosyası içermiyor.

## v2.9
- Kaynak sentetik dosyayı değiştirmeden ayrı temiz kopya üreten güvenli temizleme akışı eklendi.
- Birebir tekrarlar ve bozuk/geçersiz kayıtlar ayrılır; kısa ve yalnızca yakın-benzer kayıtlar korunur.
- Eğitim builder'ı yalnızca SHA-256 ile güncelliği doğrulanmış temiz sentetik dosyayı kullanır.
