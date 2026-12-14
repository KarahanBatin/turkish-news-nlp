# v3.0 — İlk sınıflandırma modeli

v3.0 iki ayrı çok-etiketli model eğitir:

1. `main_topics`: haberin 1-2 ana kategorisi
2. `labels`: haberle anlamlı biçimde ilişkili kategoriler

Özellik çıkarımı: TF-IDF kelime 1-2 gramları.
Sınıflandırıcı: One-vs-Rest Linear SVM.

## Kurulum

```powershell
python3 -m pip install -r requirements-v3.txt
```

## Eğitim

Önce temiz veri ve eğitim JSONL dosyalarının hazır olması gerekir:

```powershell
python3 src/clean_synthetic.py
python3 src/validate_synthetic.py --clean
python3 src/build_training_dataset.py
```

Sonra:

```powershell
python3 src/train_model.py
```

Model dosyaları `models/v3_0/` altında oluşur. Ham veya temiz veri dosyaları değiştirilmez.

## Tahmin

```powershell
python3 src/predict_news.py
```

veya:

```powershell
python3 src/predict_news.py --text "Haber metni buraya"
```

Kategori skorları 0-100 aralığında gösterilir, ancak bunlar henüz kalibre edilmiş olasılık değildir. İleriki sürümde gerçek insan etiketli doğrulama verisi arttığında kalibrasyon eklenebilir.

## Skorların anlamı

Eğitim sırasında gösterilen doğrulama skorları sentetik verinin ayrılmış bir bölümünde hesaplanır. Bu nedenle gerçek internet haberlerindeki başarı oranı olarak yorumlanmamalıdır. Gerçek + insan etiketli veri sayısı yeterli seviyeye geldiğinde ayrı gerçek test seti kullanılmalıdır.
