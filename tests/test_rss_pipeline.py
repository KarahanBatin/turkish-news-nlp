import json
import tempfile
import unittest
from pathlib import Path

from src.label_store import LabelStore
from src.news_utils import canonicalize_url, normalize_title
from src.rss_parser import parse_feed

ROOT = Path(__file__).resolve().parents[1]


class RSSPipelineTests(unittest.TestCase):
    def test_parse_feed(self):
        xml=(ROOT/"tests"/"fixtures"/"sample_rss.xml").read_bytes()
        source={"id":"test_tech","name":"Test Haber","source_category":"teknoloji","suggested_primary_category":"technology"}
        rows=parse_feed(xml,source)
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]["published_at"],"2026-08-24")
        self.assertEqual(rows[0]["suggested_primary_category"],"technology")
        self.assertNotIn("<p>",rows[0]["content"])
        self.assertEqual(rows[0]["url"],"https://example.com/haber/1")

    def test_url_and_title_normalization(self):
        self.assertEqual(canonicalize_url("https://EXAMPLE.com/a/?utm_source=x"),"https://example.com/a")
        self.assertEqual(normalize_title("  Yapay   ZEKÂ! "),normalize_title("yapay zekâ"))

    def make_store(self,tmp):
        root=Path(tmp)
        (root/"config").mkdir(parents=True)
        (root/"data"/"raw").mkdir(parents=True)
        (root/"data"/"labeled").mkdir(parents=True)
        (root/"data"/"review").mkdir(parents=True)
        (root/"config"/"categories.json").write_text(json.dumps({"categories":[{"code":"technology","label_tr":"Teknoloji"},{"code":"science","label_tr":"Bilim"}]},ensure_ascii=False),encoding="utf-8")
        return root,LabelStore(root)

    def test_label_store_and_undo(self):
        with tempfile.TemporaryDirectory() as tmp:
            root,store=self.make_store(tmp)
            raw={"id":"abc","title":"Başlık","content":"Metin","source":"Test","published_at":"2026-08-24","url":None}
            (root/"data"/"raw"/"news.jsonl").write_text(json.dumps(raw,ensure_ascii=False)+"\n",encoding="utf-8")
            saved=store.save_label("abc",["technology"],["science"])
            self.assertEqual(saved["primary_category"],"technology")
            self.assertIn("technology",saved["labels"])
            self.assertEqual(store.stats()["labeled_total"],1)
            store.undo_last()
            self.assertEqual(store.stats()["labeled_total"],0)
            self.assertEqual(store.stats()["pending_total"],1)



if __name__=="__main__": unittest.main()
