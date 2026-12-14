TURKISH NEWS NLP v2.3 GÜNCELLEME

1) Açık etiketleme uygulamasını Ctrl+C ile kapat.
2) Bu ZIP içindeki dosyaları mevcut turkish-news-nlp klasörünün üzerine çıkar.
3) Windows sorarsa dosyaları değiştir / üzerine yaz seç.
4) Mevcut data/raw/news.jsonl ve data/labeled/news.jsonl dosyalarına dokunulmaz; ZIP bunları içermez.
5) Kontrol:
   python3 src/check_project.py
6) Çalıştır:
   python3 src/labeling_app.py

Yeni:
- Kaydırmasız 3x3 hızlı kategori ekranı
- + Haber Ekle
- AI/sentetik haberleri ayrı data_origin ile saklama
- Manuel haberleri etiketleyip doğrudan ekleme
- Son işlem geri alma
