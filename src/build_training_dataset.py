"""Gerçek insan etiketli + temizlenmiş sentetik veriden eğitim setleri üretir.

Kaynak veri dosyalarını ASLA değiştirmez. Sentetik tarafta yalnızca
``data/processed/SENTETIK_HABERLER_TEMIZ.jsonl`` kullanılır ve bu dosyanın
ham kaynakla aynı temizleme turuna ait olduğu SHA-256 ile kontrol edilir.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.synthetic_data import (
    CLEAN_MANIFEST_PATH,
    CLEAN_SYNTHETIC_PATH,
    SYNTHETIC_PATH,
    file_sha256,
    validated_records,
    write_jsonl,
)

REAL_PATH = ROOT / "data" / "labeled" / "news.jsonl"
OUT_DIR = ROOT / "data" / "processed"


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().casefold())


def text_key(text: str) -> str:
    return hashlib.sha256(norm(text).encode("utf-8")).hexdigest()


def combine_title_content(title: str, content: str) -> str:
    title = re.sub(r"\s+", " ", title.strip())
    content = re.sub(r"\s+", " ", content.strip())
    if not title:
        return content
    if not content:
        return title
    if norm(content).startswith(norm(title)):
        return content
    punct = "" if title.endswith((".", "!", "?", ":")) else "."
    return f"{title}{punct} {content}"


def normalize_real_record(row: dict) -> dict | None:
    title = row.get("title")
    content = row.get("content")
    labels = row.get("labels")
    main_topics = row.get("main_topics")
    if main_topics is None:
        primary = row.get("primary_category")
        main_topics = [primary] if primary else []
    if not isinstance(title, str) or not title.strip():
        return None
    if not isinstance(content, str) or not content.strip():
        return None
    if not isinstance(main_topics, list) or not 1 <= len(main_topics) <= 2:
        return None
    if not isinstance(labels, list) or not labels:
        return None
    if any(topic not in labels for topic in main_topics):
        return None
    return {
        "text": combine_title_content(title, content),
        "main_topics": list(dict.fromkeys(main_topics)),
        "labels": list(dict.fromkeys(labels)),
    }


def load_real() -> tuple[list[dict], int]:
    rows: list[dict] = []
    invalid = 0
    if not REAL_PATH.exists():
        return rows, invalid
    for raw in REAL_PATH.read_text(encoding="utf-8-sig").splitlines():
        if not raw.strip():
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            invalid += 1
            continue
        normalized = normalize_real_record(obj)
        if normalized is None:
            invalid += 1
            continue
        rows.append(normalized)
    return rows, invalid


def clean_is_current() -> tuple[bool, str]:
    if not CLEAN_SYNTHETIC_PATH.exists() or not CLEAN_MANIFEST_PATH.exists():
        return False, "Temiz sentetik dosya/manifest yok."
    if not SYNTHETIC_PATH.exists():
        return False, "Ham sentetik dosya yok."
    try:
        manifest = json.loads(CLEAN_MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, OSError):
        return False, "Temizleme manifesti okunamadı."
    expected = manifest.get("source_sha256")
    if not expected:
        return False, "Manifestte kaynak SHA-256 yok."
    current = file_sha256(SYNTHETIC_PATH)
    if current != expected:
        return False, "Ham sentetik dosya temizlemeden sonra değişmiş."
    return True, ""


def assign_ids(rows: list[dict]) -> list[dict]:
    return [{"id": f"news_{i:06d}", **row} for i, row in enumerate(rows, 1)]


def dedupe(rows: list[dict]) -> tuple[list[dict], int]:
    seen: set[str] = set()
    out: list[dict] = []
    duplicate_count = 0
    for row in rows:
        key = text_key(row["text"])
        if key in seen:
            duplicate_count += 1
            continue
        seen.add(key)
        out.append(row)
    return out, duplicate_count


def main() -> int:
    current, reason = clean_is_current()
    if not current:
        print("Temiz sentetik veri hazır değil veya güncel değil.")
        print("Neden:", reason)
        print("Önce çalıştır: python3 src/clean_synthetic.py")
        print("Ham dosya DEĞİŞTİRİLMEZ.")
        return 1

    synthetic, synthetic_errors, synthetic_warnings = validated_records(CLEAN_SYNTHETIC_PATH)
    if synthetic_errors:
        print("Temiz sentetik dosyada beklenmeyen hata var. Eğitim seti oluşturulmadı.")
        print("Kontrol et: python3 src/validate_synthetic.py --clean")
        print(f"Hata sayısı: {len(synthetic_errors)}")
        return 1

    synthetic_clean = [
        {"text": row["text"], "main_topics": row["main_topics"], "labels": row["labels"]}
        for row in synthetic
    ]
    real, real_invalid = load_real()

    real, real_dupes = dedupe(real)
    synthetic_clean, synth_dupes = dedupe(synthetic_clean)

    seen_real = {text_key(r["text"]) for r in real}
    filtered_synthetic: list[dict] = []
    cross_dupes = 0
    for row in synthetic_clean:
        if text_key(row["text"]) in seen_real:
            cross_dupes += 1
            continue
        filtered_synthetic.append(row)

    all_with_ids = assign_ids(real + filtered_synthetic)
    real_with_ids = all_with_ids[: len(real)]
    synth_with_ids = all_with_ids[len(real) :]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    write_jsonl(OUT_DIR / "training_real.jsonl", real_with_ids)
    write_jsonl(OUT_DIR / "training_synthetic.jsonl", synth_with_ids)
    write_jsonl(OUT_DIR / "training_all.jsonl", all_with_ids)

    print("--- Eğitim Veri Setleri Hazır v2.9 ---")
    print(f"Gerçek + insan etiketli : {len(real_with_ids)}")
    print(f"Sentetik (temiz)        : {len(synth_with_ids)}")
    print(f"Toplam                  : {len(all_with_ids)}")
    print(f"Gerçek tarafta atlanan bozuk kayıt : {real_invalid}")
    print(f"Ek tam tekrar atlanan            : {real_dupes + synth_dupes + cross_dupes}")
    print(f"Sentetik uyarısı                  : {len(synthetic_warnings)}")
    print("\nOluşan dosyalar:")
    print("  data/processed/training_real.jsonl")
    print("  data/processed/training_synthetic.jsonl")
    print("  data/processed/training_all.jsonl")
    print("\nEğitim formatı: id + text + main_topics + labels")
    print("Ham ve temiz kaynak dosyalar DEĞİŞTİRİLMEDİ.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
