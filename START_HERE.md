# Turkish News NLP v2.9 — Başlangıç

## 1. Güncellemeyi mevcut projenin üzerine çıkar

v2.9 güncelleme ZIP'inde `data/` klasörü yoktur. Bu nedenle mevcut
`data/labeled/SENTETIK_HABERLER.jsonl` dosyanın üzerine yazılmaz.

## 2. Projeyi kontrol et

```powershell
python3 src/check_project.py
```

## 3. Ham sentetik dosyayı temizle

```powershell
python3 src/clean_synthetic.py
```

Bu komut ham dosyayı **yalnızca okur**. Şunları oluşturur:

- `data/processed/SENTETIK_HABERLER_TEMIZ.jsonl`
- `data/processed/SENTETIK_HABERLER_REDDEDILEN.jsonl`
- `data/processed/synthetic_clean_report.txt`
- `data/processed/synthetic_near_duplicates.txt`
- `data/processed/synthetic_clean_manifest.json`

Temizleme davranışı:

- bozuk JSON satırını temiz dosyaya almaz,
- birebir/normalize tekrarın ilkini tutar, sonrakini ayırır,
- `Siyaset &Kamu` gibi güvenli kategori yazım farklarını düzeltir,
- bilinmeyen kategorileri tahmin etmez; kaydı reddedilenler dosyasına yollar,
- kısa metinleri silmez,
- yakın benzer kayıtları otomatik silmez; ayrı raporlar.

## 4. Temiz dosyayı doğrula

```powershell
python3 src/validate_synthetic.py --clean
```

Hata 0 ise devam et.

## 5. Eğitim setini oluştur

```powershell
python3 src/build_training_dataset.py
```

Builder, temiz dosyanın ham dosyanın güncel sürümünden üretildiğini SHA-256 ile kontrol eder.
Ham dosyaya sonradan yeni veri eklersen önce `clean_synthetic.py` komutunu yeniden çalıştırman gerekir.

Kaynak dosyalar hiçbir aşamada değiştirilmez.
