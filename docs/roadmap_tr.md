# Turkish News NLP - Yol Haritası

## Tamamlananlar

- [x] Proje amacı
- [x] 9 kategorili Taksonomi v1.0
- [x] İngilizce/ASCII teknik kod + Türkçe arayüz standardı
- [x] Ana tema + multi-label ilişki yaklaşımı
- [x] Tema dağılımı ve bağımsız ilişki skoru tasarımı
- [x] JSONL veri standardı
- [x] Veri doğrulama ve istatistik araçları
- [x] Hazır sınıflandırma veri seti yerine kendi veri setimizi üretme kararı
- [x] RSS tabanlı ham haber kolektörü
- [x] Exact duplicate kontrolü
- [x] Tarayıcı tabanlı insan etiketleme uygulaması
- [x] Etiketleme ilerleme/istatistik sistemi

## Aşama 1 - Ham veri havuzu (ŞİMDİ)

1. `python3 src/collect_rss.py` ile ilk haberleri topla.
2. `python3 src/raw_stats.py` ile havuzu kontrol et.
3. Aynı komutu farklı günlerde tekrar çalıştırarak RSS havuzunu büyüt.
4. Kaynak çeşitliliği için yeni RSS kaynaklarını kontrollü biçimde `config/rss_sources.json` içine ekle.

Hedef: önce sistemi doğrulamak için 100+ ham haber; ardından düzenli büyüyen havuz.

## Aşama 2 - İnsan etiketleme (ŞİMDİ)

1. `python3 src/labeling_app.py`
2. Tarayıcıdan her haberin ana temasını seç.
3. Birden fazla ilişkili kategori varsa işaretle.
4. Belirsiz/bozuk haberleri `Atla` ile review kuyruğuna gönder.

İlk kilometre taşları:
- 100 etiketli haber: pipeline kontrolü
- 500 etiketli haber: etiketleme kurallarını yeniden denetleme
- 1.000+ etiketli haber: ilk deneysel baseline
- kategori başına ~500 kaliteli haber: dengeli v1 eğitim seti hedefi

## Aşama 3 - Veri kalite raporu

- kategori dağılımı
- haber uzunlukları
- kaynak dağılımı
- multi-label birlikte görülme oranları
- kısa/boş kayıtlar
- exact duplicate
- near-duplicate

## Aşama 4 - Train/validation/test ayrımı

Aynı veya çok benzer haberler farklı splitlere düşmeyecek şekilde veri sızıntısı önlenecek.

## Aşama 5 - İlk klasik modeller

Ana tema:
- TF-IDF unigram + bigram
- Naive Bayes
- Logistic Regression
- Linear SVM

Metrikler:
- accuracy
- macro F1
- weighted F1
- precision
- recall
- confusion matrix

## Aşama 6 - Multi-label ilişki modeli

- MultiLabelBinarizer
- One-vs-Rest
- Logistic Regression / Linear SVM
- kategori başına precision/recall/F1

## Aşama 7 - Yüzde üretimi ve kalibrasyon

Ham SVM skoruna doğrudan `%` denmeyecek.

- probability calibration
- kategori eşikleri
- calibration curve
- uygun metrikler

Son kullanıcı çıktısı:
- ana tema
- toplamı %100 tema dağılımı
- her kategori için bağımsız 0-100 ilişki skoru

## Aşama 8 - Anahtar kelime ve haber benzerliği

- TF-IDF n-gram anahtar ifadeler
- cosine similarity
- aynı olay/near-duplicate tespiti

## Aşama 9 - Açıklanabilirlik

- model kararını etkileyen kelimeler
- linear model katsayıları
- gerekirse LIME/SHAP

## Aşama 10 - Ürünleştirme

- FastAPI backend
- React frontend
- PostgreSQL
- Docker
- testler
- GitHub Actions

## Aşama 11 - BERTurk karşılaştırması

Klasik sistem aynı test setinde BERTurk ile kıyaslanacak:
- F1
- hız
- model boyutu
- CPU/GPU maliyeti
- eğitim süresi
