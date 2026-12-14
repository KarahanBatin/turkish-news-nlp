# Veri Toplama Politikası v1.0

## Amaç

Hazır sınıflandırma veri seti kullanmak yerine kendi Türkçe haber havuzumuzu oluşturmak.

## İlk toplama yöntemi

İlk sürümde resmi olarak sunulan RSS akışlarından şu alanlar alınır:

- başlık
- RSS özeti/metni
- kaynak
- kaynak kategorisi
- URL
- yayın tarihi

Tam haber sayfasını otomatik kazıma ilk sürümde kapalıdır. Bunun nedeni kaynak kullanım koşulları, telif ve site yapılarındaki değişiklikler nedeniyle sistemi gereksiz kırılgan hale getirmemektir.

## Kaynak etiketi nasıl kullanılır?

Örneğin TRT'nin ekonomi RSS akışından gelen haber için `suggested_primary_category=economy_finance` kaydedilebilir. Bu değer yalnızca etiketleme ekranında öneri olarak görünür.

Eğitim etiketine otomatik dönüşmez.

İnsan etiketleyici haberi okuyup:

- `primary_category`
- `labels`

alanlarını onaylar veya değiştirir.

## Neden bu yaklaşım?

Kaynakların kendi haber bölümleri bizim taksonomimizle birebir aynı değildir. Özellikle `gündem`, `dünya`, `yaşam`, `bilim-teknoloji` gibi bölümleri tek bir NLP kategorisine otomatik eşlemek veri kalitesini bozar.

## Tekrar kontrolü

Kolektör ilk aşamada şu exact tekrarları engeller:

1. aynı kayıt kimliği
2. aynı normalize URL
3. aynı başlık + içerik hash'i
4. aynı normalize başlık

Aynı olayı farklı ifadelerle anlatan near-duplicate haberler ileride TF-IDF/cosine similarity ile ayrıca ele alınacaktır.

## GitHub

Ham haber metinleri `data/raw/news.jsonl` içinde yerel tutulur ve GitHub'a gönderilmez. Kod, şema, taksonomi ve izin verilen küçük örnekler depoda tutulabilir.

## Kaynak çeşitliliği

Tek haber kaynağıyla nihai model eğitilmemelidir. İlk sürüm altyapıyı doğrulamak için TRT Haber RSS ile başlar. Sonraki aşamada farklı yayın dili ve editoryal stile sahip ek kaynaklar, her kaynağın kullanım koşulları kontrol edilerek eklenir.
