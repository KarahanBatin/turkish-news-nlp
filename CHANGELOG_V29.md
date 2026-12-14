# v2.9

- `clean_synthetic.py` eklendi.
- Ham `SENTETIK_HABERLER.jsonl` artık temizleme sırasında yalnızca okunur.
- Ayrı `SENTETIK_HABERLER_TEMIZ.jsonl` ve reddedilenler dosyası oluşturulur.
- Güvenli kategori boşluk/yazım normalizasyonu eklendi.
- Birebir/normalize tekrarlar temiz kopyadan çıkarılır.
- Yakın benzerlikler otomatik silinmez; raporlanır.
- Kısa metinler korunur.
- Builder artık yalnızca temiz sentetik dosyayı kullanır.
- Builder, manifest SHA-256 ile temiz dosyanın ham dosyaya güncel olup olmadığını kontrol eder.
- `validate_synthetic.py --clean` seçeneği eklendi.
- Güncelleme paketi kullanıcı `data/` dosyalarını içermez.
