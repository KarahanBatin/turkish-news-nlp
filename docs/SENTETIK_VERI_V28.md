# Sentetik veri biçimi — v2.8

Sentetik AI verisi tek dosyada tutulur:

`data/labeled/SENTETIK_HABERLER.jsonl`

Her satır yalnızca üç alan içerir:

```json
{"text":"Haber metni","main_topics":["Teknoloji"],"labels":["Teknoloji","Bilim"]}
```

İzin verilen kategoriler yalnızca şunlardır: Ekonomi & Finans, Siyaset & Kamu, Spor, Teknoloji, Bilim, Sağlık, Eğitim, Kültür & Sanat, Çevre & İklim.

`title` ve `content` sentetik kaynak formatından kaldırılmıştır. Gerçek RSS haberlerindeki başlık ve içerik, eğitim seti hazırlanırken program tarafından `text` alanında birleştirilir. Kaynak `news.jsonl` dosyası değiştirilmez.

Metin uzunluğu artık katı hata değildir. 40 kelime ve üzeri normal kabul edilir; 20–39 ve 20 altı kayıtlar yalnızca uyarı olarak gösterilir.

UTF-8 BOM bulunan dosyalar desteklenir.

Kontrol:

`python3 src/validate_synthetic.py`

Eğitim çıktısı:

`python3 src/build_training_dataset.py`

Bu komut yalnızca `data/processed/` altındaki türetilmiş dosyaları yazar. `data/labeled/SENTETIK_HABERLER.jsonl`, `data/labeled/news.jsonl` ve `data/raw/news.jsonl` değiştirilmez.
