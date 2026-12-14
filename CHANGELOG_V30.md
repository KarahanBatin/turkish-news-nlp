# v3.0 Değişiklikleri

- İlk çalışan makine öğrenmesi modeli eklendi.
- TF-IDF (1-2 kelime n-gram) özellik çıkarımı eklendi.
- One-vs-Rest Linear SVM ile `main_topics` modeli eklendi.
- One-vs-Rest Linear SVM ile `labels` modeli eklendi.
- Sentetik holdout üzerinde teknik Micro/Macro F1 ve Exact Match raporu eklendi.
- Final model tüm mevcut eğitim kayıtlarıyla yeniden eğitilip `models/v3_0/` altına kaydediliyor.
- `predict_news.py` ile metin test etme eklendi.
- `model_info.py` ile model sürüm/eğitim bilgisi görüntüleme eklendi.
- Türkçe I/İ için basit ön işleme eklendi.
- Veri dosyalarına dokunulmaz. v3.0 güncelleme ZIP'i `data/` ve `models/` içermez.
