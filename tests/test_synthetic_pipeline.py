import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from src.clean_synthetic import clean_file
from src.synthetic_data import (
    canonical_simple_record,
    find_near_duplicates,
    read_simple_jsonl,
    validate_simple_record,
    validated_records,
)


def words(n: int, seed: str = "kelime") -> str:
    return " ".join(f"{seed}{i}" for i in range(n))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SyntheticPipelineTests(unittest.TestCase):
    def test_three_field_format_and_turkish_categories(self):
        row = {
            "text": words(80),
            "main_topics": ["Teknoloji"],
            "labels": ["Teknoloji", "Ekonomi & Finans"],
        }
        result = validate_simple_record(row)
        self.assertEqual(result.errors, [])
        self.assertEqual(result.record["main_topics"], ["technology"])
        self.assertEqual(result.record["labels"], ["technology", "economy_finance"])

    def test_safe_category_spacing_is_normalized(self):
        row = {
            "text": words(60),
            "main_topics": ["Siyaset& Kamu"],
            "labels": ["Siyaset &Kamu"],
        }
        canonical, errors, _, changed = canonical_simple_record(row)
        self.assertEqual(errors, [])
        self.assertTrue(changed)
        self.assertEqual(canonical["main_topics"], ["Siyaset & Kamu"])
        self.assertEqual(canonical["labels"], ["Siyaset & Kamu"])

    def test_old_title_content_fields_are_rejected(self):
        row = {
            "title": "Başlık",
            "content": words(80),
            "main_topics": ["Bilim"],
            "labels": ["Bilim"],
        }
        result = validate_simple_record(row)
        self.assertTrue(any("fazladan alan" in e for e in result.errors))
        self.assertTrue(any("eksik alan" in e for e in result.errors))

    def test_short_text_is_warning_not_error(self):
        row = {"text": words(25), "main_topics": ["Spor"], "labels": ["Spor"]}
        result = validate_simple_record(row)
        self.assertEqual(result.errors, [])
        self.assertTrue(result.warnings)

    def test_invalid_subcategory_is_error(self):
        row = {
            "text": words(60),
            "main_topics": ["Spor"],
            "labels": ["Spor", "Futbol"],
        }
        result = validate_simple_record(row)
        self.assertTrue(any("bilinmeyen kategori" in e for e in result.errors))

    def test_bom_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SENTETIK_HABERLER.jsonl"
            row = {"text": words(60), "main_topics": ["Eğitim"], "labels": ["Eğitim"]}
            path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8-sig")
            parsed, errors = read_simple_jsonl(path)
            self.assertEqual(len(parsed), 1)
            self.assertEqual(errors, [])

    def test_exact_duplicate_text_is_error_in_raw_validator(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SENTETIK_HABERLER.jsonl"
            base = {"text": words(60, "a"), "main_topics": ["Eğitim"], "labels": ["Eğitim"]}
            path.write_text(
                json.dumps(base, ensure_ascii=False) + "\n" + json.dumps(base, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            valid, errors, _ = validated_records(path)
            self.assertEqual(len(valid), 1)
            self.assertTrue(any("aynı/normalize edilmiş metin" in e for e in errors))

    def test_cleaner_never_changes_source_and_separates_bad_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source.jsonl"
            clean = root / "clean.jsonl"
            rejected = root / "rejected.jsonl"
            report = root / "report.txt"
            manifest = root / "manifest.json"
            near = root / "near.txt"

            good = {"text": words(50, "iyi"), "main_topics": ["Teknoloji"], "labels": ["Teknoloji"]}
            typo = {"text": words(50, "siyaset"), "main_topics": ["Siyaset &Kamu"], "labels": ["Siyaset& Kamu"]}
            short = {"text": words(10, "kisa"), "main_topics": ["Sağlık"], "labels": ["Sağlık"]}
            invalid_category = {"text": words(50, "x"), "main_topics": ["Spor"], "labels": ["Spor", "Futbol"]}
            payload = "\n".join([
                json.dumps(good, ensure_ascii=False),
                json.dumps(good, ensure_ascii=False),  # duplicate
                json.dumps(typo, ensure_ascii=False),
                json.dumps(short, ensure_ascii=False),
                '{"text":"bozuk",',
                json.dumps(invalid_category, ensure_ascii=False),
            ]) + "\n"
            source.write_text(payload, encoding="utf-8-sig")
            before_hash = sha(source)
            before_bytes = source.read_bytes()

            stats = clean_file(source, clean, rejected, report, manifest, near)

            self.assertEqual(sha(source), before_hash)
            self.assertEqual(source.read_bytes(), before_bytes)
            self.assertEqual(stats.total, 6)
            self.assertEqual(stats.kept, 3)
            self.assertEqual(stats.exact_duplicates, 1)
            self.assertEqual(stats.parse_errors, 1)
            self.assertEqual(stats.invalid_records, 1)
            self.assertEqual(stats.very_short, 1)
            self.assertGreaterEqual(stats.safely_fixed, 1)

            clean_rows = [json.loads(x) for x in clean.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(clean_rows), 3)
            self.assertEqual(clean_rows[1]["main_topics"], ["Siyaset & Kamu"])
            self.assertEqual(clean_rows[1]["labels"], ["Siyaset & Kamu"])

            clean_valid, clean_errors, _ = validated_records(clean)
            self.assertEqual(len(clean_valid), 3)
            self.assertEqual(clean_errors, [])

    def test_near_duplicate_detector(self):
        base = " ".join(["şehir", "ulaşım", "yeni", "sistem", "deneme"] * 25)
        changed = base.replace("deneme", "pilot", 2)
        records = [{"text": base}, {"text": changed}]
        found = find_near_duplicates(records, threshold=0.5)
        self.assertTrue(found)


if __name__ == "__main__":
    unittest.main()
