"""İşlenmiş eğitim JSONL dosyalarını doğrular."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES_PATH = ROOT / "config" / "categories.json"
REQUIRED_FIELDS = {"id", "title", "content", "main_topics", "labels"}


def load_category_codes() -> set[str]:
    data = json.loads(CATEGORIES_PATH.read_text(encoding="utf-8"))
    return {item["code"] for item in data["categories"]}


def validate_record(record: object, category_codes: set[str]) -> list[str]:
    if not isinstance(record, dict):
        return ["kayıt JSON nesnesi olmalı"]
    errors: list[str] = []
    missing = REQUIRED_FIELDS - set(record)
    if missing:
        errors.append("eksik alanlar: " + ", ".join(sorted(missing)))
        return errors
    if not str(record.get("id", "")).strip():
        errors.append("id boş")
    for field in ("title", "content"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            errors.append(f"{field} boş olamaz")
    mains = record.get("main_topics")
    labels = record.get("labels")
    if not isinstance(mains, list) or not 1 <= len(mains) <= 2:
        errors.append("main_topics 1 veya 2 kategori içermeli")
        mains = []
    if not isinstance(labels, list) or not labels:
        errors.append("labels boş olmayan liste olmalı")
        labels = []
    if len(mains) != len(set(mains)):
        errors.append("main_topics içinde tekrar var")
    if len(labels) != len(set(labels)):
        errors.append("labels içinde tekrar var")
    for value in mains:
        if value not in category_codes:
            errors.append(f"geçersiz ana konu: {value}")
        elif value not in labels:
            errors.append(f"ana konu labels içinde değil: {value}")
    for value in labels:
        if value not in category_codes:
            errors.append(f"geçersiz label: {value}")
    return errors


def validate_jsonl(path: Path) -> int:
    category_codes = load_category_codes()
    seen_ids: set[str] = set()
    total = invalid = 0
    with path.open("r", encoding="utf-8") as file:
        for line_number, raw_line in enumerate(file, start=1):
            if not raw_line.strip():
                continue
            total += 1
            try:
                record = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                invalid += 1
                print(f"[HATA] Satır {line_number}: JSON bozuk - {exc}")
                continue
            errors = validate_record(record, category_codes)
            rid = str(record.get("id", "")) if isinstance(record, dict) else ""
            if rid in seen_ids:
                errors.append(f"tekrar eden id: {rid}")
            if rid:
                seen_ids.add(rid)
            if errors:
                invalid += 1
                print(f"[HATA] Satır {line_number}, id={rid or '?'}")
                for error in errors:
                    print(f"       - {error}")
    print("\n--- Doğrulama Özeti ---")
    print(f"Toplam kayıt : {total}")
    print(f"Geçerli kayıt: {total-invalid}")
    print(f"Hatalı kayıt : {invalid}")
    return 0 if invalid == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Turkish News NLP eğitim JSONL doğrulayıcı")
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args()
    if not args.jsonl.exists():
        print(f"Dosya bulunamadı: {args.jsonl}")
        return 2
    return validate_jsonl(args.jsonl)


if __name__ == "__main__":
    sys.exit(main())
