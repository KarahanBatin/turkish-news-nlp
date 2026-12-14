# v3.1

- Yerel, tarayıcı tabanlı model deneme ekranı eklendi.
- `src/web_app.py` yalnızca `127.0.0.1` üzerinde çalışır ve modeli bellekte bir kez yükler.
- Haber metni sayfaya yapıştırılıp tekrar tekrar analiz edilebilir; her denemede PowerShell komutu yazmak gerekmez.
- Sonuç ekranında ana konu, ilişkili kategoriler ve dokuz kategori skoru gösterilir.
- `MODEL_SITESINI_AC.bat` çift tıklamayla siteyi başlatır ve tarayıcıyı otomatik açar.
- Veri ve model dosyaları güncelleme paketine dahil edilmemiştir; mevcut `data/` ve `models/` korunur.
