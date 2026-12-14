# Sentetik Veri Politikası — v2.8

Sentetik haberler tek bir JSONL dosyasında tutulur ve gerçek insan etiketli haberlerden kaynak seviyesinde ayrı kalır.

Kaynak sentetik kayıt biçimi:

```json
{"text":"...","main_topics":["Teknoloji"],"labels":["Teknoloji","Bilim"]}
```

Yalnızca dokuz ana kategori kullanılabilir. Alt konular kategori olarak eklenmez.

Kaynak kayıtlarında AI/model adı, ID, URL, kaynak veya teknik metadata tutulması gerekmez. Teknik ID'ler eğitim seti oluşturulurken program tarafından üretilir.

Sentetik veriler gerçek insan etiketli test/doğrulama setinin yerine geçmemelidir. Gerçek insan etiketli veri ayrı tutulmaya devam eder.
