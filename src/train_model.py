"""v3.0 ilk Türkçe haber sınıflandırma modelini eğitir."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    import sklearn
except ImportError:
    print("scikit-learn kurulu değil.")
    print("Kurulum: python3 -m pip install -r requirements-v3.txt")
    raise SystemExit(1)

from src.ml_pipeline import (
    MODEL_DIR,
    RANDOM_STATE,
    TRAIN_ALL_PATH,
    TRAIN_REAL_PATH,
    TRAIN_SYNTH_PATH,
    evaluate_models,
    load_categories,
    make_classifier,
    make_mlb,
    make_vectorizer,
    read_jsonl,
    save_model_bundle,
)


def main() -> int:
    if not TRAIN_ALL_PATH.exists():
        print("Eğitim seti bulunamadı.")
        print("Önce çalıştır: python3 src/build_training_dataset.py")
        return 1

    all_rows = read_jsonl(TRAIN_ALL_PATH)
    synth_rows = read_jsonl(TRAIN_SYNTH_PATH)
    real_rows = read_jsonl(TRAIN_REAL_PATH)
    if len(all_rows) < 100:
        print(f"Eğitim için veri çok az: {len(all_rows)}")
        return 1
    if len(synth_rows) < 100:
        print("Teknik doğrulama için yeterli sentetik kayıt yok.")
        return 1

    codes, code_to_tr = load_categories()
    mlb = make_mlb(codes)

    # Teknik doğrulama yalnızca sentetik veri üzerinde yapılır. Gerçek veri azsa
    # gerçek performans gibi raporlanmaması için doğrulama setine karıştırılmaz.
    train_rows, val_rows = train_test_split(
        synth_rows,
        test_size=0.15,
        random_state=RANDOM_STATE,
        shuffle=True,
    )

    vectorizer_dev = make_vectorizer()
    X_train = vectorizer_dev.fit_transform([r["text"] for r in train_rows])
    X_val = vectorizer_dev.transform([r["text"] for r in val_rows])
    y_main_train = mlb.transform([r["main_topics"] for r in train_rows])
    y_label_train = mlb.transform([r["labels"] for r in train_rows])
    y_main_val = mlb.transform([r["main_topics"] for r in val_rows])
    y_label_val = mlb.transform([r["labels"] for r in val_rows])

    print("--- Model Eğitimi v3.0 ---")
    print(f"Toplam eğitim kaydı         : {len(all_rows)}")
    print(f"Sentetik teknik train       : {len(train_rows)}")
    print(f"Sentetik teknik doğrulama   : {len(val_rows)}")
    print(f"Gerçek + insan etiketli     : {len(real_rows)}")
    print(f"TF-IDF özellik sayısı       : {X_train.shape[1]}")
    print("\n1/2 Ana konu modeli eğitiliyor (Linear SVM)...")
    main_dev = make_classifier()
    main_dev.fit(X_train, y_main_train)
    print("2/2 İlişkili etiket modeli eğitiliyor (Linear SVM)...")
    label_dev = make_classifier()
    label_dev.fit(X_train, y_label_train)

    metrics = evaluate_models(main_dev, label_dev, X_val, y_main_val, y_label_val)
    print("\n--- SENTETİK TEKNİK DOĞRULAMA ---")
    print("Bu skor gerçek haber performansı değildir.")
    print(
        "Ana konu  | Micro F1: {:.3f} | Macro F1: {:.3f} | Exact: {:.3f}".format(
            metrics["main_topics"]["micro_f1"],
            metrics["main_topics"]["macro_f1"],
            metrics["main_topics"]["exact_match"],
        )
    )
    print(
        "Etiketler | Micro F1: {:.3f} | Macro F1: {:.3f} | Exact: {:.3f}".format(
            metrics["labels"]["micro_f1"],
            metrics["labels"]["macro_f1"],
            metrics["labels"]["exact_match"],
        )
    )

    print("\nFinal model tüm mevcut eğitim verisiyle yeniden eğitiliyor...")
    vectorizer = make_vectorizer()
    X_all = vectorizer.fit_transform([r["text"] for r in all_rows])
    y_main_all = mlb.transform([r["main_topics"] for r in all_rows])
    y_label_all = mlb.transform([r["labels"] for r in all_rows])
    main_model = make_classifier()
    label_model = make_classifier()
    main_model.fit(X_all, y_main_all)
    label_model.fit(X_all, y_label_all)

    metadata = {
        "model_version": "3.0",
        "trained_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "algorithm": "TF-IDF (1-2 word ngrams) + One-vs-Rest Linear SVM",
        "training_records": len(all_rows),
        "synthetic_records": len(synth_rows),
        "real_human_records": len(real_rows),
        "feature_count": int(X_all.shape[1]),
        "categories": [{"code": c, "label_tr": code_to_tr[c]} for c in codes],
        "technical_validation": metrics,
        "validation_note": "Sentetik holdout skorudur; gerçek haber performansı olarak yorumlanmamalıdır.",
        "score_note": "Tahmin 0-100 skorları kalibre edilmiş olasılık değildir.",
        "sklearn_version": sklearn.__version__,
    }
    save_model_bundle(vectorizer, main_model, label_model, metadata)
    (MODEL_DIR / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("\nMODEL HAZIR:")
    print("  models/v3_0/tfidf.joblib")
    print("  models/v3_0/main_topics_svm.joblib")
    print("  models/v3_0/labels_svm.joblib")
    print("  models/v3_0/metadata.json")
    print("  models/v3_0/metrics.json")
    print("\nTest etmek için:")
    print("  MODEL_SITESINI_AC.bat  (çift tıkla)")
    print("  veya: python3 src/web_app.py")
    print("  terminal: python3 src/predict_news.py")
    print("\nVeri değişince aynı komutu tekrar çalıştırarak yeni modeli oluşturabilirsin.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
