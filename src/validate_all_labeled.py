"""Gerçek insan etiketli veriyi ve 3 alanlı sentetik dosyayı birlikte kontrol eder."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.synthetic_data import SYNTHETIC_PATH, validated_records

REAL_PATH = ROOT / "data" / "labeled" / "news.jsonl"
CATEGORIES_PATH = ROOT / "config" / "categories.json"


def category_codes() -> set[str]:
    data = json.loads(CATEGORIES_PATH.read_text(encoding="utf-8-sig"))
    return {item["code"] for item in data["categories"]}


def validate_real(row: object, valid: set[str]) -> list[str]:
    if not isinstance(row, dict):
        return ["kayıt nesne değil"]
    errors: list[str] = []
    for key in ["title", "content", "labels"]:
        if key not in row:
            errors.append(f"eksik alan: {key}")
    labels = row.get("labels")
    if not isinstance(labels, list) or not labels:
        errors.append("labels boş/liste değil")
        labels = []
    invalid = [x for x in labels if x not in valid]
    if invalid:
        errors.append(f"geçersiz labels: {invalid}")
    mains = row.get("main_topics")
    if mains is None:
        primary = row.get("primary_category")
        mains = [primary] if primary else []
    if not isinstance(mains, list) or not 1 <= len(mains) <= 2:
        errors.append("main_topics 1 veya 2 olmalı")
    else:
        for topic in mains:
            if topic not in valid:
                errors.append(f"geçersiz ana konu: {topic}")
            elif topic not in labels:
                errors.append(f"ana konu labels içinde değil: {topic}")
    return errors


def main() -> int:
    valid = category_codes()
    real_total = real_bad = 0
    if REAL_PATH.exists():
        for line_no, raw in enumerate(REAL_PATH.read_text(encoding="utf-8-sig").splitlines(), 1):
            if not raw.strip():
                continue
            real_total += 1
            try:
                row = json.loads(raw)
            except json.JSONDecodeError as exc:
                real_bad += 1
                print(f"[GERÇEK HATA] satır {line_no}: JSON bozuk: {exc}")
                continue
            errors = validate_real(row, valid)
            if errors:
                real_bad += 1
                print(f"[GERÇEK HATA] satır {line_no}: " + "; ".join(errors))

    synthetic, synth_errors, synth_warnings = validated_records(SYNTHETIC_PATH)
    print("\n--- Toplu Doğrulama v2.8 ---")
    print(f"Gerçek etiketli : {real_total} (hatalı {real_bad})")
    print(f"Sentetik geçerli: {len(synthetic)}")
    print(f"Sentetik hatalı : {len(synth_errors)}")
    print(f"Sentetik uyarı  : {len(synth_warnings)}")
    if synth_errors:
        print("\nİlk sentetik hatalar:")
        for error in synth_errors[:30]:
            print("  -", error)
    return 1 if real_bad or synth_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
