# v2.8

- Sentetik kaynak şeması `text + main_topics + labels` olarak sadeleştirildi.
- `title/content` zorunluluğu kaldırıldı.
- 80–180 kelime katı doğrulaması kaldırıldı; kısa metinler uyarı oldu.
- UTF-8 BOM (`utf-8-sig`) desteği eklendi.
- Yalnızca dokuz ana kategori doğrulanmaya devam ediyor.
- Tam tekrar ve yakın benzerlik kontrolü `text` alanına taşındı.
- Yakın benzerlik taraması büyük veri dosyaları için daha hafif LSH düzenine geçirildi.
- Eğitim seti `id + text + main_topics + labels` üretir.
- Gerçek haberlerde `title + content` yalnızca işlenmiş eğitim çıktısında `text` olarak birleştirilir.
- Kaynak veri dosyalarına yazma yapılmaz.
