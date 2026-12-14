# Sentetik veriyi doğrudan yapıştırma — v2.8

Tüm sentetik kayıtları şu tek dosyanın sonuna ekle:

`data/labeled/SENTETIK_HABERLER.jsonl`

Her kayıt tek fiziksel satırda şu biçimde olmalı:

```json
{"text":"Haber metni","main_topics":["Spor"],"labels":["Spor"]}
```

Kayıtlarda yalnızca `text`, `main_topics`, `labels` alanları bulunur.

Kontrol için:

```powershell
python3 src/validate_synthetic.py
```

Hata sayısı 0 ise:

```powershell
python3 src/build_training_dataset.py
```
