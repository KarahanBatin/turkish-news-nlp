import json
import tempfile
import unittest
from pathlib import Path

from src.label_store import LabelStore
from src.package_parser import parse_package_text


class PackageImportTests(unittest.TestCase):
    def make_store(self, tmp):
        root = Path(tmp)
        (root / "config").mkdir(parents=True)
        (root / "data" / "raw").mkdir(parents=True)
        (root / "data" / "labeled").mkdir(parents=True)
        (root / "data" / "review").mkdir(parents=True)
        (root / "config" / "categories.json").write_text(
            json.dumps({"categories": [
                {"code": "economy_finance", "label_tr": "Ekonomi & Finans"},
                {"code": "technology", "label_tr": "Teknoloji"},
                {"code": "science", "label_tr": "Bilim"},
            ]}, ensure_ascii=False),
            encoding="utf-8",
        )
        (root / "data" / "raw" / "news.jsonl").write_text("", encoding="utf-8")
        return LabelStore(root)

    def test_parse_ai_package(self):
        text = """[TURKISH_NEWS_NLP_PACKAGE_V1]
TUR: YAPAY_ZEKA
BASLIK: Yapay zekâ şirketi yeni işlemci geliştirdi
KAYNAK: Sentetik
URL:
TARIH: 2026-08-24
URETEN: ChatGPT
ANA_KONULAR: Teknoloji | Ekonomi & Finans
ILISKILI: Teknoloji | Ekonomi & Finans | Bilim
---HABER---
Şirket, yeni işlemcisinin araştırma ve yapay zekâ uygulamalarında kullanılacağını, yatırımların gelecek yıl da süreceğini açıkladı.
---SON---"""
        packages = parse_package_text(text)
        self.assertEqual(len(packages), 1)
        self.assertEqual(packages[0]["data_origin"], "synthetic_ai")
        self.assertEqual(packages[0]["main_topics_raw"], ["Teknoloji", "Ekonomi & Finans"])

    def test_batch_parse(self):
        one = """[TURKISH_NEWS_NLP_PACKAGE_V1]
TUR: YAPAY_ZEKA
BASLIK: Birinci sentetik haber başlığı
KAYNAK: Sentetik
URL:
TARIH: 2026-08-24
URETEN: Kimi
ANA_KONULAR: Teknoloji
ILISKILI: Teknoloji | Bilim
---HABER---
Bu sentetik haber, teknoloji ve bilim alanlarında yeterince uzun bir örnek metindir.
---SON---"""
        two = one.replace("Birinci", "İkinci")
        self.assertEqual(len(parse_package_text(one + "\n\n" + two)), 2)

    def test_add_real_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = self.make_store(tmp)
            saved = store.add_package_labeled(
                title="Gerçek ekonomi haberinin örnek başlığı",
                content="Merkez bankası ödeme sistemlerinde yeni bir teknik düzenlemeye gidildiğini ve limitlerin güncellendiğini açıkladı.",
                data_origin="real_manual",
                source="Örnek Haber",
                url="https://example.com/haber/123",
                published_at="2026-08-24",
                main_topics_raw=["Ekonomi & Finans"],
                labels_raw=["Ekonomi & Finans", "Teknoloji"],
            )
            self.assertEqual(saved["data_origin"], "real_manual")
            self.assertEqual(saved["primary_category"], "economy_finance")
            self.assertIn("technology", saved["labels"])

    def test_real_package_requires_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = self.make_store(tmp)
            with self.assertRaises(ValueError):
                store.add_package_labeled(
                    title="Gerçek haber başlığı örneği",
                    content="Bu haber metni gerçek bir haber paketini test etmek için yeterince uzun bir örnek metindir.",
                    data_origin="real_manual",
                    source="Örnek Haber",
                    url=None,
                    published_at="2026-08-24",
                    main_topics_raw=["Teknoloji"],
                    labels_raw=["Teknoloji"],
                )


if __name__ == "__main__":
    unittest.main()
