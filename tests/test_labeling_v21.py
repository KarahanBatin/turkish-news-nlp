import json, tempfile, unittest
from pathlib import Path
from src.label_store import LabelStore

ROOT=Path(__file__).resolve().parents[1]

class LabelingV21Tests(unittest.TestCase):
    def build_store(self):
        td=tempfile.TemporaryDirectory(); root=Path(td.name)
        (root/'config').mkdir();(root/'data/raw').mkdir(parents=True);(root/'data/labeled').mkdir(parents=True);(root/'data/review').mkdir(parents=True)
        (root/'config/categories.json').write_text((ROOT/'config/categories.json').read_text(encoding='utf-8'),encoding='utf-8')
        row={"id":"x1","title":"Karma haber","content":"Sağlık ve teknoloji haberi","source":"test","published_at":"2026-08-24"}
        (root/'data/raw/news.jsonl').write_text(json.dumps(row,ensure_ascii=False)+'\n',encoding='utf-8')
        return td,LabelStore(root)

    def test_single_topic(self):
        td,store=self.build_store()
        try:
            x=store.save_label('x1',['health'],['health','technology'])
            self.assertEqual(x['topic_mode'],'single');self.assertEqual(x['primary_category'],'health')
        finally: td.cleanup()

    def test_mixed_topics(self):
        td,store=self.build_store()
        try:
            x=store.save_label('x1',['health','technology'],['health','technology','politics_public'])
            self.assertEqual(x['topic_mode'],'mixed');self.assertIsNone(x['primary_category']);self.assertEqual(len(x['main_topics']),2)
        finally: td.cleanup()

    def test_max_two_topics(self):
        td,store=self.build_store()
        try:
            with self.assertRaises(ValueError):store.save_label('x1',['health','technology','science'],['health','technology','science'])
        finally: td.cleanup()

if __name__=='__main__':unittest.main()
