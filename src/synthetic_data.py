"""Sentetik JSONL kayıtlarını doğrulama, normalize etme ve eğitim formatına dönüştürme yardımcıları."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES_PATH = ROOT / "config" / "categories.json"
SYNTHETIC_PATH = ROOT / "data" / "labeled" / "SENTETIK_HABERLER.jsonl"
CLEAN_SYNTHETIC_PATH = ROOT / "data" / "processed" / "SENTETIK_HABERLER_TEMIZ.jsonl"
CLEAN_MANIFEST_PATH = ROOT / "data" / "processed" / "synthetic_clean_manifest.json"
REJECTED_SYNTHETIC_PATH = ROOT / "data" / "processed" / "SENTETIK_HABERLER_REDDEDILEN.jsonl"
CLEAN_REPORT_PATH = ROOT / "data" / "processed" / "synthetic_clean_report.txt"
NEAR_DUPLICATE_REPORT_PATH = ROOT / "data" / "processed" / "synthetic_near_duplicates.txt"

ALLOWED_FIELDS = {"text", "main_topics", "labels"}
SHORT_WARNING_WORDS = 40
VERY_SHORT_WARNING_WORDS = 20


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def normalize_category_key(value: str) -> str:
    """Kategori adlarında güvenli ve anlamı değiştirmeyen yazım farklarını normalize eder.

    Örn: ``Siyaset &Kamu``, ``Siyaset& Kamu`` ve ``Siyaset ve Kamu`` aynı anahtara döner.
    Bilinmeyen alt kategorileri ana kategoriye tahmin ederek eşleştirmez.
    """
    value = unicodedata.normalize("NFKC", value or "")
    value = normalize_space(value)
    value = re.sub(r"\s*&\s*", "&", value)
    value = re.sub(r"\s+ve\s+", "&", value, flags=re.IGNORECASE)
    return value.casefold()


def load_category_maps() -> tuple[dict[str, str], dict[str, str]]:
    data = json.loads(CATEGORIES_PATH.read_text(encoding="utf-8-sig"))
    tr_to_code: dict[str, str] = {}
    code_to_tr: dict[str, str] = {}
    for item in data["categories"]:
        code = item["code"]
        label = item["label_tr"]
        tr_to_code[normalize_category_key(label)] = code
        tr_to_code[normalize_category_key(code)] = code
        code_to_tr[code] = label
    return tr_to_code, code_to_tr


def normalize_for_duplicate(text: str) -> str:
    text = normalize_space(text).casefold()
    text = re.sub(r"\d+(?:[.,]\d+)?", "<num>", text)
    text = re.sub(r"[^\wçğıöşü<> ]+", " ", text, flags=re.UNICODE)
    return normalize_space(text)


def word_count(text: str) -> int:
    return len(re.findall(r"\b\w+[’'\-]?\w*\b", text or "", flags=re.UNICODE))


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_categories(values: object, tr_to_code: dict[str, str], field_name: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    if not isinstance(values, list):
        return [], [f"{field_name} liste olmalı"]
    resolved: list[str] = []
    for value in values:
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field_name} içinde boş/geçersiz değer var")
            continue
        raw = value.strip()
        code = tr_to_code.get(normalize_category_key(raw))
        if code is None:
            errors.append(f"{field_name} içinde bilinmeyen kategori: {raw}")
            continue
        if code in resolved:
            errors.append(f"{field_name} içinde tekrar eden kategori: {raw}")
            continue
        resolved.append(code)
    return resolved, errors


@dataclass
class ValidationResult:
    record: dict | None
    errors: list[str]
    warnings: list[str]


def validate_simple_record(raw: object) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(raw, dict):
        return ValidationResult(None, ["kayıt JSON nesnesi olmalı"], warnings)

    extra = set(raw) - ALLOWED_FIELDS
    missing = ALLOWED_FIELDS - set(raw)
    if extra:
        errors.append("fazladan alan(lar): " + ", ".join(sorted(extra)))
    if missing:
        errors.append("eksik alan(lar): " + ", ".join(sorted(missing)))

    text = raw.get("text")
    if not isinstance(text, str) or not normalize_space(text):
        errors.append("text boş veya metin değil")
        clean_text = ""
    else:
        clean_text = normalize_space(text)
        wc = word_count(clean_text)
        if wc < VERY_SHORT_WARNING_WORDS:
            warnings.append(f"text çok kısa; kelime={wc}")
        elif wc < SHORT_WARNING_WORDS:
            warnings.append(f"text kısa; kelime={wc}")

    tr_to_code, _ = load_category_maps()
    mains, main_errors = resolve_categories(raw.get("main_topics"), tr_to_code, "main_topics")
    labels, label_errors = resolve_categories(raw.get("labels"), tr_to_code, "labels")
    errors.extend(main_errors)
    errors.extend(label_errors)

    if not 1 <= len(mains) <= 2:
        errors.append("main_topics 1 veya 2 kategori içermeli")
    if not 1 <= len(labels) <= 4:
        errors.append("labels 1-4 kategori içermeli")
    for topic in mains:
        if topic not in labels:
            errors.append(f"ana konu labels içinde değil: {topic}")

    if errors:
        return ValidationResult(None, errors, warnings)

    return ValidationResult(
        {"text": clean_text, "main_topics": mains, "labels": labels},
        errors,
        warnings,
    )


def canonical_simple_record(raw: object) -> tuple[dict | None, list[str], list[str], bool]:
    """Kayıt geçerliyse kanonik Türkçe kategori adlarıyla döndürür.

    Son boolean, yalnızca güvenli bir normalizasyon/düzeltme yapılıp yapılmadığını gösterir.
    Bilinmeyen kategori için tahmin yapılmaz; kayıt hata olarak döner.
    """
    result = validate_simple_record(raw)
    if result.record is None:
        return None, result.errors, result.warnings, False

    _, code_to_tr = load_category_maps()
    canonical = {
        "text": result.record["text"],
        "main_topics": [code_to_tr[c] for c in result.record["main_topics"]],
        "labels": [code_to_tr[c] for c in result.record["labels"]],
    }
    changed = canonical != raw
    return canonical, result.errors, result.warnings, changed


def _token_shingles(text: str, n: int = 3) -> set[str]:
    tokens = normalize_for_duplicate(text).split()
    if len(tokens) < n:
        return {" ".join(tokens)} if tokens else set()
    return {" ".join(tokens[i:i+n]) for i in range(len(tokens)-n+1)}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def find_near_duplicates(records: list[dict], threshold: float = 0.72) -> list[tuple[int, int, float]]:
    """Yaklaşık yakın-benzerlik taraması; yakın kayıtları otomatik silmez."""
    shingle_sets = [_token_shingles(r["text"]) for r in records]
    buckets: dict[int, list[int]] = defaultdict(list)
    candidate_pairs: set[tuple[int, int]] = set()

    for i, shingles in enumerate(shingle_sets):
        signature = sorted(
            int.from_bytes(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest(), "big")
            for s in shingles
        )[:16]
        for sig in signature:
            bucket = buckets[sig]
            for j in bucket[-250:]:
                candidate_pairs.add((j, i))
            bucket.append(i)

    found: list[tuple[int, int, float]] = []
    for i, j in sorted(candidate_pairs):
        score = _jaccard(shingle_sets[i], shingle_sets[j])
        if score >= threshold:
            found.append((i, j, score))
    return found


def read_simple_jsonl(path: Path = SYNTHETIC_PATH) -> tuple[list[dict], list[tuple[int, str]]]:
    rows: list[dict] = []
    parse_errors: list[tuple[int, str]] = []
    if not path.exists():
        return rows, parse_errors
    for line_no, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            parse_errors.append((line_no, str(exc)))
            continue
        rows.append({"__line__": line_no, "__raw__": obj})
    return rows, parse_errors


def validated_records(path: Path = SYNTHETIC_PATH) -> tuple[list[dict], list[str], list[str]]:
    parsed, parse_errors = read_simple_jsonl(path)
    errors = [f"satır {line_no}: JSON bozuk: {msg}" for line_no, msg in parse_errors]
    warnings: list[str] = []
    valid: list[dict] = []

    seen_texts: dict[str, int] = {}
    for wrapped in parsed:
        line_no = wrapped["__line__"]
        result = validate_simple_record(wrapped["__raw__"])
        warnings.extend(f"satır {line_no}: {warning}" for warning in result.warnings)
        if result.errors:
            errors.extend(f"satır {line_no}: {error}" for error in result.errors)
            continue
        assert result.record is not None
        text_key = normalize_for_duplicate(result.record["text"])
        if text_key in seen_texts:
            errors.append(
                f"satır {line_no}: aynı/normalize edilmiş metin daha önce satır {seen_texts[text_key]} içinde var"
            )
            continue
        seen_texts[text_key] = line_no
        result.record["_source_line"] = line_no
        valid.append(result.record)

    for i, j, score in find_near_duplicates(valid):
        warnings.append(
            f"yakın benzerlik: satır {valid[i]['_source_line']} ↔ {valid[j]['_source_line']} (Jaccard={score:.2f})"
        )
    return valid, errors, warnings


def write_jsonl(path: Path, rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
