# Turkish News NLP — v2.9

Türkçe haberlerde ana konu ve çoklu konu ilişkilerini sınıflandırmak için hazırlanan veri/model projesi.

## Sentetik veri akışı

AI üretimlerini tek ham dosyada tut:

`data/labeled/SENTETIK_HABERLER.jsonl`

Kayıt biçimi:

```json
{"text":"Haber metni","main_topics":["Teknoloji"],"labels":["Teknoloji","Bilim"]}
```

Ham dosyayı doğrudan eğitim girdisi yapmak yerine önce güvenli temiz kopya üret:

```powershell
python3 src/clean_synthetic.py
```

Orijinal dosya değiştirilmez. Temiz çıktı:

`data/processed/SENTETIK_HABERLER_TEMIZ.jsonl`

Reddedilen kayıtlar:

`data/processed/SENTETIK_HABERLER_REDDEDILEN.jsonl`

Temiz dosyayı kontrol et:

```powershell
python3 src/validate_synthetic.py --clean
```

Ardından eğitim setlerini üret:

```powershell
python3 src/build_training_dataset.py
```

Builder yalnızca güncel temiz sentetik dosyayı kullanır. Ham sentetik dosya temizleme sonrasında değişmişse eğitim oluşturmayı durdurur ve yeniden temizleme ister.

## Temizleme ilkeleri

- JSON bozuksa kayıt ayrılır; otomatik tahminle onarılmaz.
- Birebir/normalize edilmiş tekrarın ilk kaydı tutulur, sonraki tekrar çıkarılır.
- Güvenli yazım farkları otomatik normalize edilir (`Siyaset &Kamu` → `Siyaset & Kamu`).
- Bilinmeyen alt kategori ana kategoriye tahmin edilmez.
- Kısa metinler korunur; uzunluk tek başına silme nedeni değildir.
- Yakın benzerlikler yanlış pozitif riski nedeniyle otomatik silinmez; raporlanır.

## Veri güvenliği

v2.9 güncelleme ZIP'i `data/` klasörü içermez. Mevcut kullanıcı verilerinin üzerine yazmaz.
