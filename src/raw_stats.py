"""Ham haber havuzunun durumunu gösterir."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATH = ROOT / "data" / "raw" / "news.jsonl"
LABELED_PATH = ROOT / "data" / "labeled" / "news.jsonl"
SKIPPED_PATH = ROOT / "data" / "review" / "skipped.jsonl"


def read_jsonl(path: Path):
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Ham haber istatistikleri")
    parser.add_argument("jsonl", nargs="?", type=Path, default=DEFAULT_PATH)
    args = parser.parse_args()

    raw = read_jsonl(args.jsonl)
    labeled = read_jsonl(LABELED_PATH)
    skipped = read_jsonl(SKIPPED_PATH)
    done = {str(x.get("id")) for x in labeled} | {str(x.get("id")) for x in skipped}

    print(f"Toplam ham haber : {len(raw)}")
    print(f"Etiketlenmiş     : {len(labeled)}")
    print(f"Atlanmış         : {len(skipped)}")
    print(f"Bekleyen         : {sum(1 for r in raw if str(r.get('id')) not in done)}")

    by_source = Counter(r.get("source_id") or r.get("source") or "unknown" for r in raw)
    print("\nKaynak dağılımı:")
    for name, count in by_source.most_common():
        print(f"  {name:24} {count}")

    suggested = Counter(r.get("suggested_primary_category") or "manual_review" for r in raw)
    print("\nKaynak-temelli öneri dağılımı (nihai etiket değildir):")
    for name, count in suggested.most_common():
        print(f"  {name:24} {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
