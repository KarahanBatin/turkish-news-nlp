TURKISH NEWS NLP v2.8 UPDATE

Bu paket veri dosyası içermez.
Mevcut data/labeled/SENTETIK_HABERLER.jsonl dosyanız üzerine yazılmaz.

Yeni sentetik format:
{"text":"...","main_topics":["Teknoloji"],"labels":["Teknoloji","Bilim"]}

Kurulum:
1) ZIP içindeki turkish-news-nlp klasörünü mevcut proje klasörünün üzerine çıkarın.
2) Dosya değiştirme sorusunda kod/doküman dosyalarının değiştirilmesine izin verin.
3) data/labeled/SENTETIK_HABERLER.jsonl pakette bulunmadığı için mevcut veri dosyanız etkilenmez.
4) python3 src/check_project.py
5) python3 src/validate_synthetic.py
6) Hata=0 ise python3 src/build_training_dataset.py
