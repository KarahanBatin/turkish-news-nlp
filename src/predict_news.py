"""Eğitilmiş v3.0 modelini etkileşimli veya --text ile test eder."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from src.ml_pipeline import load_model_bundle, predict_text
except ImportError as exc:
    print("Model bağımlılıkları eksik olabilir.")
    print("Kurulum: python3 -m pip install -r requirements-v3.txt")
    raise SystemExit(1) from exc


def main() -> int:
    parser = argparse.ArgumentParser(description="Türkçe haber kategorisi tahmini")
    parser.add_argument("--text", help="Tahmin edilecek haber metni")
    parser.add_argument("--json", action="store_true", help="Sonucu JSON yaz")
    args = parser.parse_args()

    text = args.text
    if not text:
        print("Haber metnini yapıştır. Bitince Enter'a bas:")
        text = input("> ").strip()

    try:
        bundle = load_model_bundle()
        result = predict_text(text, bundle)
    except (FileNotFoundError, ValueError) as exc:
        print("HATA:", exc)
        if isinstance(exc, FileNotFoundError):
            print("Önce çalıştır: python3 src/train_model.py")
        return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print("\n--- TAHMİN ---")
    print("Ana konu :", ", ".join(result["main_topics"]))
    print("İlişkili :", ", ".join(result["labels"]))
    print("\nKategori skorları:")
    for item in result["category_scores"]:
        print(f"  {item['category']:<20} {item['score']:>5.1f}")
    print("\nNot:", result["score_note"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
