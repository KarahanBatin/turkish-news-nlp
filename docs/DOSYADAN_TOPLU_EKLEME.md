# Dosyadan toplu haber ekleme

Bu yol, yapay zekâdan yüzlerce/binlerce hazır etiketli haber alıp web arayüzüne tek tek yapıştırmamak için kullanılır.

## Sentetik AI haberleri

1. `docs/AI_1000_HABER_PROMPT.txt` içeriğini ChatGPT/Kimi vb. modele ver.
2. Modelin ürettiği paketleri kopyala.
3. `data/import/inbox/AI_HABERLERI_BURAYA_YAPISTIR.txt` dosyasının en altına yapıştır.
4. Yeni cevap geldikçe aynı dosyanın sonuna eklemeye devam et.
5. İçe aktar:

```bash
python3 src/import_inbox.py
```

Aynı dosyayı tekrar çalıştırmak güvenlidir. Önceden eklenen başlık/URL'ler tekrar eklenmez; yalnızca yeni paketler alınır.

## Gerçek haberler

Gerçek haber için iki yöntem vardır:

- RSS: `python3 src/collect_rss.py` → ardından `python3 src/labeling_app.py` ile manuel etiketleme.
- Doğrulanmış paket: `data/import/inbox/GERCEK_HABER_PAKETLERI_BURAYA_YAPISTIR.txt` dosyasına paket yapıştır → `python3 src/import_inbox.py`.

Gerçek paketlerde `KAYNAK` ve `URL` zorunludur.

## Veri ayrımı

- RSS gerçek haber: `data_origin = real_rss`
- Elle/doğrulanmış gerçek paket: `data_origin = real_manual`
- AI üretimi: `data_origin = synthetic_ai`

Dağılımı görmek için:

```bash
python3 src/data_mix_stats.py
```

Sentetik veriler eğitimde kullanılabilir; final doğrulama/test seti gerçek haberlerden oluşturulmalıdır.
