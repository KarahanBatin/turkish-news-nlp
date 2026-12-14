"""Etiketli veri setinde gerçek/sentetik dağılımını gösterir."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data" / "labeled" / "news.jsonl"


def main() -> int:
    if not PATH.exists():
        print("Etiketli veri bulunamadı: data/labeled/news.jsonl")
        return 0

    rows = []
    for line in PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass

    origins = Counter(row.get("data_origin", "unknown") for row in rows)
    by_origin = defaultdict(Counter)
    for row in rows:
        origin = row.get("data_origin", "unknown")
        topics = row.get("main_topics") or ([row.get("primary_category")] if row.get("primary_category") else [])
        for topic in topics:
            if topic:
                by_origin[origin][topic] += 1

    print(f"Toplam etiketli haber: {len(rows)}\n")
    print("Veri kökeni:")
    for origin, count in origins.most_common():
        print(f"  {origin:<20} {count}")

    print("\nAna konu dağılımı / veri kökeni:")
    for origin in sorted(by_origin):
        print(f"\n[{origin}]")
        for topic, count in by_origin[origin].most_common():
            print(f"  {topic:<24} {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
