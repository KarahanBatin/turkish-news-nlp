Turkish News NLP v3.0

Bu paket yalnızca model kodu güncellemesidir.
DATA DOSYASI İÇERMEZ.
MODEL DOSYASI İÇERMEZ.
Mevcut SENTETIK_HABERLER.jsonl ve diğer kullanıcı verilerinin üzerine yazmaz.

1) ZIP'i proje klasörünün üzerine çıkar.
2) Gerekirse bağımlılıkları kur:
   python3 -m pip install -r requirements-v3.txt
3) Eğitim:
   python3 src/train_model.py
4) Test:
   python3 src/predict_news.py

Veriyi daha sonra değiştirirsen temizleme + build işlemlerini yeniden çalıştırıp train_model.py komutunu tekrar çalıştırabilirsin.
