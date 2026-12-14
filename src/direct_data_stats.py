"""Gerçek ve 3 alanlı sentetik dosyanın kısa istatistiğini verir."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.synthetic_data import SYNTHETIC_PATH, validated_records

REAL_PATH = ROOT / "data" / "labeled" / "news.jsonl"


def main() -> int:
    real = 0
    real_labels = Counter()
    if REAL_PATH.exists():
        for line in REAL_PATH.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            real += 1
            real_labels.update(row.get("labels") or [])

    synthetic, errors, warnings = validated_records(SYNTHETIC_PATH)
    synth_labels = Counter(topic for row in synthetic for topic in row["labels"])

    print(f"Gerçek insan etiketli : {real}")
    print(f"Sentetik geçerli       : {len(synthetic)}")
    print(f"Sentetik hatalı        : {len(errors)}")
    print(f"Sentetik uyarı         : {len(warnings)}")
    print(f"Toplam kullanılabilir  : {real + len(synthetic)}")

    print("\nSentetik etiket dağılımı:")
    for name, count in synth_labels.most_common():
        print(f"  {name:24} {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
