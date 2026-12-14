import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DatasetRuleTests(unittest.TestCase):
    def test_categories_unique(self):
        data = json.loads((ROOT / "config" / "categories.json").read_text(encoding="utf-8"))
        codes = [item["code"] for item in data["categories"]]
        self.assertEqual(len(codes), 9)
        self.assertEqual(len(codes), len(set(codes)))

    def test_sample_primary_is_in_labels(self):
        path = ROOT / "data" / "labeled" / "sample_news.jsonl"
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            self.assertIn(record["primary_category"], record["labels"])


if __name__ == "__main__":
    unittest.main()
