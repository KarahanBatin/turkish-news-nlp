# data/raw

Bu klasör, kendi toplama kodumuzun ürettiği ham haber havuzunu içerir.

Ana dosya çalışma sırasında oluşur:

- `news.jsonl`

Bu dosya GitHub'a gönderilmez. `.gitignore` tarafından hariç tutulur.

Her kayıt RSS kaynağından gelen başlık, özet/metin, URL, yayın tarihi ve yalnızca etiketleme kolaylığı için `suggested_primary_category` alanını içerir.

Önemli: Kaynak kategorisi gerçek eğitim etiketi değildir. Nihai `primary_category` ve `labels` insan etiketlemesiyle `data/labeled/news.jsonl` içine yazılır.
