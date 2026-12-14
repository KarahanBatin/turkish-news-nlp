"""İşlenmiş eğitim JSONL dosyası için kategori istatistikleri üretir."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def load_records(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Turkish News NLP veri istatistikleri")
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args()
    records = load_records(args.jsonl)
    main_counts = Counter(topic for row in records for topic in row.get("main_topics", []))
    label_counts = Counter(label for row in records for label in row.get("labels", []))
    label_sizes = Counter(len(row.get("labels", [])) for row in records)
    mixed = sum(1 for row in records if len(row.get("main_topics", [])) == 2)
    print(f"Toplam haber: {len(records)}")
    print(f"Çift ana konulu: {mixed}")
    print("\nAna konu dağılımı:")
    for category, count in main_counts.most_common():
        print(f"  {category:24} {count}")
    print("\nTüm etiketlerin dağılımı:")
    for category, count in label_counts.most_common():
        print(f"  {category:24} {count}")
    print("\nHaber başına etiket sayısı:")
    for size, count in sorted(label_sizes.items()):
        print(f"  {size} etiket: {count} haber")


if __name__ == "__main__":
    main()
