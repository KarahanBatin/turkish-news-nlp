"""Proje v2.9 iskeletini kontrol eder; mevcut kullanıcı verisini asla değiştirmez."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC = ROOT / "data" / "labeled" / "SENTETIK_HABERLER.jsonl"
REQUIRED = [
    "config/categories.json",
    "config/rss_sources.json",
    "src/collect_rss.py",
    "src/labeling_app.py",
    "src/synthetic_data.py",
    "src/validate_synthetic.py",
    "src/clean_synthetic.py",
    "src/validate_all_labeled.py",
    "src/build_training_dataset.py",
]
missing = [item for item in REQUIRED if not (ROOT / item).exists()]
if missing:
    print("Eksik dosyalar:")
    for item in missing:
        print(f"  - {item}")
    raise SystemExit(1)

SYNTHETIC.parent.mkdir(parents=True, exist_ok=True)
if not SYNTHETIC.exists():
    SYNTHETIC.touch()
    print("Yeni boş sentetik dosya oluşturuldu:", SYNTHETIC.relative_to(ROOT))
else:
    print("Mevcut sentetik dosya korundu:", SYNTHETIC.relative_to(ROOT))
    print(f"Boyut: {SYNTHETIC.stat().st_size:,} bayt")

print("Proje v2.9 hazır.")
print("Sentetik kayıt formatı: text + main_topics + labels")
print("Ham sentetik dosya: data/labeled/SENTETIK_HABERLER.jsonl")
print("Temizleme komutu : python3 src/clean_synthetic.py")
