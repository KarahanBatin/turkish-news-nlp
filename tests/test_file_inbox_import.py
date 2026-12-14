import json
import tempfile
import unittest
from pathlib import Path

from src.import_inbox import import_file
from src.label_store import LabelStore


class FileInboxImportTests(unittest.TestCase):
    def make_store(self, root: Path) -> LabelStore:
        (root / "config").mkdir(parents=True)
        (root / "data" / "raw").mkdir(parents=True)
        (root / "data" / "labeled").mkdir(parents=True)
        (root / "data" / "review").mkdir(parents=True)
        (root / "config" / "categories.json").write_text(
            json.dumps({"categories": [
                {"code": "technology", "label_tr": "Teknoloji"},
                {"code": "science", "label_tr": "Bilim"},
            ]}, ensure_ascii=False),
            encoding="utf-8",
        )
        (root / "data" / "raw" / "news.jsonl").write_text("", encoding="utf-8")
        return LabelStore(root)

    def test_file_import_and_rerun_skips_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.make_store(root)
            file_path = root / "batch.txt"
            file_path.write_text("""# yorum satırı
[TURKISH_NEWS_NLP_PACKAGE_V1]
TUR: YAPAY_ZEKA
BASLIK: Yapay zekâ laboratuvarı yeni işlemci geliştirdi
URETEN: ChatGPT
ANA_KONULAR: Teknoloji
ILISKILI: Teknoloji | Bilim
---HABER---
Araştırma ekibi, yapay zekâ uygulamalarına yönelik yeni işlemci mimarisini tanıttı ve performans testlerinin sürdüğünü açıkladı.
---SON---
""", encoding="utf-8")
            first = import_file(file_path, store)
            self.assertEqual(first["imported"], 1)
            self.assertEqual(first["duplicates"], 0)
            second = import_file(file_path, store)
            self.assertEqual(second["imported"], 0)
            self.assertEqual(second["duplicates"], 1)

    def test_broken_package_does_not_block_valid_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.make_store(root)
            file_path = root / "batch.txt"
            file_path.write_text("""[TURKISH_NEWS_NLP_PACKAGE_V1]
TUR: YAPAY_ZEKA
BASLIK: Bozuk paket
URETEN: Kimi
ANA_KONULAR: Teknoloji
ILISKILI: Teknoloji
Bu blokta HABER işaretleri yok.

[TURKISH_NEWS_NLP_PACKAGE_V1]
TUR: YAPAY_ZEKA
BASLIK: Bilim ekibi yeni sensör sistemi geliştirdi
URETEN: Kimi
ANA_KONULAR: Bilim
ILISKILI: Bilim | Teknoloji
---HABER---
Araştırmacılar deneysel ölçümlerde kullanılmak üzere yeni bir sensör sistemi geliştirdiklerini ve test sonuçlarını değerlendirdiklerini bildirdi.
---SON---
""", encoding="utf-8")
            result = import_file(file_path, store)
            self.assertEqual(result["packages"], 2)
            self.assertEqual(result["imported"], 1)
            self.assertEqual(len(result["errors"]), 1)


if __name__ == "__main__":
    unittest.main()
