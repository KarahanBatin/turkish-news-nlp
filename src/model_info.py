"""Kaydedilmiş v3.0 modelinin eğitim bilgisini gösterir."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "models" / "v3_0" / "metadata.json"

if not META.exists():
    print("Model henüz yok. Önce: python3 src/train_model.py")
    raise SystemExit(1)

meta = json.loads(META.read_text(encoding="utf-8-sig"))
print("--- Model Bilgisi ---")
print("Sürüm              :", meta.get("model_version"))
print("Eğitim zamanı      :", meta.get("trained_at"))
print("Algoritma           :", meta.get("algorithm"))
print("Toplam kayıt        :", meta.get("training_records"))
print("Sentetik kayıt      :", meta.get("synthetic_records"))
print("Gerçek insan etiketi:", meta.get("real_human_records"))
print("TF-IDF özellik      :", meta.get("feature_count"))
print("Not                 :", meta.get("validation_note"))
