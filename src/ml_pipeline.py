"""v3.0 TF-IDF + Linear SVM eğitim/tahmin yardımcıları."""
from __future__ import annotations

import json
import math
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, f1_score, hamming_loss
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES_PATH = ROOT / "config" / "categories.json"
TRAIN_ALL_PATH = ROOT / "data" / "processed" / "training_all.jsonl"
TRAIN_SYNTH_PATH = ROOT / "data" / "processed" / "training_synthetic.jsonl"
TRAIN_REAL_PATH = ROOT / "data" / "processed" / "training_real.jsonl"
MODEL_DIR = ROOT / "models" / "v3_0"
RANDOM_STATE = 42


def turkish_lower(text: str) -> str:
    """Türkçe I/İ dönüşümünü koruyarak basit Unicode normalizasyonu."""
    text = unicodedata.normalize("NFKC", text or "")
    text = text.translate(str.maketrans({"I": "ı", "İ": "i"}))
    text = text.lower()
    return re.sub(r"\s+", " ", text).strip()


def load_categories() -> tuple[list[str], dict[str, str]]:
    data = json.loads(CATEGORIES_PATH.read_text(encoding="utf-8-sig"))
    codes = [item["code"] for item in data["categories"]]
    code_to_tr = {item["code"]: item["label_tr"] for item in data["categories"]}
    return codes, code_to_tr


def read_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    if not path.exists():
        return rows
    for line_no, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}: satır {line_no} JSON bozuk: {exc}") from exc
        text = row.get("text")
        mains = row.get("main_topics")
        labels = row.get("labels")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{path}: satır {line_no} text geçersiz")
        if not isinstance(mains, list) or not mains:
            raise ValueError(f"{path}: satır {line_no} main_topics geçersiz")
        if not isinstance(labels, list) or not labels:
            raise ValueError(f"{path}: satır {line_no} labels geçersiz")
        rows.append({"text": text.strip(), "main_topics": mains, "labels": labels})
    return rows


def make_vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(
        preprocessor=turkish_lower,
        lowercase=False,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.995,
        sublinear_tf=True,
        max_features=90000,
        token_pattern=r"(?u)\b\w\w+\b",
        dtype=np.float32,
    )


def make_classifier() -> OneVsRestClassifier:
    return OneVsRestClassifier(
        LinearSVC(C=1.0, class_weight="balanced", random_state=RANDOM_STATE)
    )


def make_mlb(codes: list[str]) -> MultiLabelBinarizer:
    mlb = MultiLabelBinarizer(classes=codes)
    mlb.fit([[]])
    return mlb


def _decision_matrix(model: OneVsRestClassifier, X) -> np.ndarray:
    scores = np.asarray(model.decision_function(X), dtype=float)
    if scores.ndim == 1:
        scores = scores.reshape(-1, 1)
    return scores


def _main_binary_from_scores(scores: np.ndarray) -> np.ndarray:
    """Ana konu için pozitif sınıfları kullan; 0 ise top1, 2'den fazlaysa top2."""
    out = np.zeros_like(scores, dtype=int)
    for i, row in enumerate(scores):
        positive = np.flatnonzero(row > 0)
        if len(positive) == 0:
            positive = np.array([int(np.argmax(row))])
        elif len(positive) > 2:
            positive = np.argsort(row)[-2:]
        out[i, positive] = 1
    return out


def _label_binary_from_scores(scores: np.ndarray) -> np.ndarray:
    """İlişkili etiketler için 0 eşiği; hiçbiri yoksa top1, en fazla 4."""
    out = np.zeros_like(scores, dtype=int)
    for i, row in enumerate(scores):
        positive = np.flatnonzero(row > 0)
        if len(positive) == 0:
            positive = np.array([int(np.argmax(row))])
        elif len(positive) > 4:
            positive = np.argsort(row)[-4:]
        out[i, positive] = 1
    return out


def evaluate_models(main_model, label_model, X, y_main, y_labels) -> dict:
    main_scores = _decision_matrix(main_model, X)
    label_scores = _decision_matrix(label_model, X)
    pred_main = _main_binary_from_scores(main_scores)
    pred_labels = _label_binary_from_scores(label_scores)

    return {
        "main_topics": {
            "exact_match": float(accuracy_score(y_main, pred_main)),
            "micro_f1": float(f1_score(y_main, pred_main, average="micro", zero_division=0)),
            "macro_f1": float(f1_score(y_main, pred_main, average="macro", zero_division=0)),
            "hamming_loss": float(hamming_loss(y_main, pred_main)),
        },
        "labels": {
            "exact_match": float(accuracy_score(y_labels, pred_labels)),
            "micro_f1": float(f1_score(y_labels, pred_labels, average="micro", zero_division=0)),
            "macro_f1": float(f1_score(y_labels, pred_labels, average="macro", zero_division=0)),
            "hamming_loss": float(hamming_loss(y_labels, pred_labels)),
        },
    }


def _score_to_percent(score: float) -> float:
    """Linear SVM decision değerini okunabilir 0-100 skora dönüştürür.

    Bu değer kalibre edilmiş olasılık değildir; yalnızca karşılaştırmalı model skorudur.
    """
    score = max(-20.0, min(20.0, float(score)))
    return 100.0 / (1.0 + math.exp(-score))


@dataclass
class LoadedModel:
    vectorizer: TfidfVectorizer
    main_model: OneVsRestClassifier
    label_model: OneVsRestClassifier
    codes: list[str]
    code_to_tr: dict[str, str]
    metadata: dict


def save_model_bundle(vectorizer, main_model, label_model, metadata: dict, model_dir: Path = MODEL_DIR) -> None:
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, model_dir / "tfidf.joblib")
    joblib.dump(main_model, model_dir / "main_topics_svm.joblib")
    joblib.dump(label_model, model_dir / "labels_svm.joblib")
    (model_dir / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load_model_bundle(model_dir: Path = MODEL_DIR) -> LoadedModel:
    required = [
        model_dir / "tfidf.joblib",
        model_dir / "main_topics_svm.joblib",
        model_dir / "labels_svm.joblib",
        model_dir / "metadata.json",
    ]
    missing = [p for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError("Model henüz eğitilmemiş: " + ", ".join(str(p) for p in missing))
    codes, code_to_tr = load_categories()
    return LoadedModel(
        vectorizer=joblib.load(model_dir / "tfidf.joblib"),
        main_model=joblib.load(model_dir / "main_topics_svm.joblib"),
        label_model=joblib.load(model_dir / "labels_svm.joblib"),
        codes=codes,
        code_to_tr=code_to_tr,
        metadata=json.loads((model_dir / "metadata.json").read_text(encoding="utf-8-sig")),
    )


def predict_text(text: str, bundle: LoadedModel | None = None) -> dict:
    if bundle is None:
        bundle = load_model_bundle()
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if len(clean) < 8:
        raise ValueError("Tahmin için metin çok kısa.")

    X = bundle.vectorizer.transform([clean])
    main_scores = _decision_matrix(bundle.main_model, X)[0]
    label_scores = _decision_matrix(bundle.label_model, X)[0]
    main_binary = _main_binary_from_scores(main_scores.reshape(1, -1))[0]
    label_binary = _label_binary_from_scores(label_scores.reshape(1, -1))[0]

    main_idx = np.flatnonzero(main_binary)
    label_idx = np.flatnonzero(label_binary)

    ranked_main = sorted(range(len(bundle.codes)), key=lambda i: main_scores[i], reverse=True)
    category_scores = [
        {
            "code": bundle.codes[i],
            "category": bundle.code_to_tr[bundle.codes[i]],
            "score": round(_score_to_percent(main_scores[i]), 1),
        }
        for i in ranked_main
    ]

    return {
        "main_topics": [bundle.code_to_tr[bundle.codes[i]] for i in main_idx],
        "labels": [bundle.code_to_tr[bundle.codes[i]] for i in label_idx],
        "category_scores": category_scores,
        "score_note": "Skorlar kalibre edilmiş olasılık değildir; Linear SVM karar skorunun 0-100 gösterimidir.",
    }
