"""Ham veya temiz 3 alanlı sentetik JSONL dosyasını doğrular."""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.synthetic_data import CLEAN_SYNTHETIC_PATH, SYNTHETIC_PATH, validated_records, word_count


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean", action="store_true", help="Temizlenmiş data/processed dosyasını kontrol et")
    args = parser.parse_args()
    path = CLEAN_SYNTHETIC_PATH if args.clean else SYNTHETIC_PATH

    records, errors, warnings = validated_records(path)

    print("--- Sentetik Veri Kontrolü v2.9 ---")
    try:
        shown_path = path.relative_to(ROOT)
    except ValueError:
        shown_path = path
    print(f"Dosya   : {shown_path}")
    print(f"Geçerli : {len(records)}")
    print(f"Hata    : {len(errors)}")
    print(f"Uyarı   : {len(warnings)}")

    if errors:
        print("\nHatalar:")
        for error in errors[:100]:
            print(f"  - {error}")
        if len(errors) > 100:
            print(f"  ... {len(errors) - 100} hata daha")

    if warnings:
        print("\nUyarılar (uzunluk/benzerlik eğitim setini otomatik reddetmez):")
        for warning in warnings[:100]:
            print(f"  - {warning}")
        if len(warnings) > 100:
            print(f"  ... {len(warnings) - 100} uyarı daha")

    mains = Counter(topic for row in records for topic in row["main_topics"])
    modes = Counter("single" if len(row["main_topics"]) == 1 else "mixed" for row in records)
    counts = [word_count(row["text"]) for row in records]

    if records:
        print("\nAna konu kullanımları:")
        for name, count in mains.most_common():
            print(f"  {name:24} {count}")
        print(f"\nTek ana konulu : {modes['single']}")
        print(f"Çift ana konulu: {modes['mixed']}")
        print("\nMetin uzunluğu (katı hata kuralı değil):")
        print(f"  Minimum : {min(counts)} kelime")
        print(f"  Ortalama: {sum(counts)/len(counts):.1f} kelime")
        print(f"  Maksimum: {max(counts)} kelime")
        print(f"  <20     : {sum(c < 20 for c in counts)}")
        print(f"  20-39   : {sum(20 <= c < 40 for c in counts)}")
        print(f"  40+     : {sum(c >= 40 for c in counts)}")

    if errors:
        if args.clean:
            print("\nSONUÇ: TEMİZ DOSYADA HATA VAR — clean_synthetic.py çıktısını kontrol et.")
        else:
            print("\nSONUÇ: HAM DOSYADA HATA VAR — python3 src/clean_synthetic.py çalıştır.")
        return 1
    if warnings:
        print("\nSONUÇ: GEÇERLİ — yalnızca uyarılar var; eğitim seti oluşturulabilir.")
        return 0
    print("\nSONUÇ: GEÇERLİ.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
