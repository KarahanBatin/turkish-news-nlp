"""Kopyala-yapıştır haber paketlerini ayrıştırır.

Desteklenen biçim: TURKISH_NEWS_NLP_PACKAGE_V1
Bir metinde birden fazla paket bulunabilir.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

HEADER = "[TURKISH_NEWS_NLP_PACKAGE_V1]"
CONTENT_START = "---HABER---"
CONTENT_END = "---SON---"

FIELD_ALIASES = {
    "TUR": "type",
    "TYPE": "type",
    "BASLIK": "title",
    "BAŞLIK": "title",
    "TITLE": "title",
    "KAYNAK": "source",
    "SOURCE": "source",
    "URL": "url",
    "TARIH": "published_at",
    "TARİH": "published_at",
    "DATE": "published_at",
    "URETEN": "generator_name",
    "ÜRETEN": "generator_name",
    "GENERATOR": "generator_name",
    "ANA_KONULAR": "main_topics",
    "ANA KONULAR": "main_topics",
    "MAIN_TOPICS": "main_topics",
    "ILISKILI": "labels",
    "İLİŞKİLİ": "labels",
    "LABELS": "labels",
}

TYPE_ALIASES = {
    "GERCEK": "real_manual",
    "GERÇEK": "real_manual",
    "REAL": "real_manual",
    "REAL_MANUAL": "real_manual",
    "YAPAY_ZEKA": "synthetic_ai",
    "YAPAY ZEKA": "synthetic_ai",
    "YAPAY ZEKÂ": "synthetic_ai",
    "AI": "synthetic_ai",
    "SYNTHETIC_AI": "synthetic_ai",
    "KENDIM_YAZDIM": "manual_written",
    "MANUAL_WRITTEN": "manual_written",
}


def _clean_fences(text: str) -> str:
    text = text.strip().replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def _split_values(value: str) -> list[str]:
    return [x.strip() for x in re.split(r"\s*[|,;]\s*", value or "") if x.strip()]


def parse_package_text(text: str) -> list[dict[str, Any]]:
    text = _clean_fences(text)
    if not text:
        raise ValueError("Paket alanı boş")
    if HEADER not in text:
        raise ValueError(f"Paket başlığı bulunamadı: {HEADER}")

    chunks = text.split(HEADER)[1:]
    packages: list[dict[str, Any]] = []
    for number, raw_chunk in enumerate(chunks, start=1):
        chunk = raw_chunk.strip()
        if not chunk:
            continue
        if CONTENT_START not in chunk or CONTENT_END not in chunk:
            raise ValueError(f"Paket {number}: {CONTENT_START} / {CONTENT_END} bölümü eksik")
        before, after = chunk.split(CONTENT_START, 1)
        content, _tail = after.split(CONTENT_END, 1)
        fields: dict[str, Any] = {}
        for line in before.splitlines():
            line = line.strip()
            if not line or ":" not in line:
                continue
            key, value = line.split(":", 1)
            canonical = FIELD_ALIASES.get(key.strip().upper())
            if canonical:
                fields[canonical] = value.strip()

        raw_type = str(fields.get("type", "")).strip().upper()
        data_origin = TYPE_ALIASES.get(raw_type)
        if not data_origin:
            raise ValueError(f"Paket {number}: TUR alanı GERCEK, YAPAY_ZEKA veya KENDIM_YAZDIM olmalı")

        package = {
            "data_origin": data_origin,
            "title": str(fields.get("title", "")).strip(),
            "source": str(fields.get("source", "")).strip(),
            "url": str(fields.get("url", "")).strip() or None,
            "published_at": str(fields.get("published_at", "")).strip() or None,
            "generator_name": str(fields.get("generator_name", "")).strip() or None,
            "main_topics_raw": _split_values(str(fields.get("main_topics", ""))),
            "labels_raw": _split_values(str(fields.get("labels", ""))),
            "content": content.strip(),
        }
        packages.append(package)

    if not packages:
        raise ValueError("Geçerli paket bulunamadı")
    return packages
