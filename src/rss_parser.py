"""RSS/Atom XML içeriğini proje haber kayıtlarına dönüştürür."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any

from src.news_utils import (
    canonicalize_url,
    content_hash,
    normalize_whitespace,
    parse_rss_date,
    stable_news_id,
    strip_html,
    utc_now_iso,
)


def _local_name(tag: str) -> str:
    return tag.split("}")[-1].lower()


def _child_text(node: ET.Element, *names: str) -> str | None:
    wanted = {name.lower() for name in names}
    for child in list(node):
        if _local_name(child.tag) in wanted:
            text = "".join(child.itertext()).strip()
            if text:
                return text
    return None


def _entry_link(node: ET.Element) -> str | None:
    # RSS <link>URL</link>
    for child in list(node):
        if _local_name(child.tag) != "link":
            continue
        text = (child.text or "").strip()
        if text:
            return text
        href = child.attrib.get("href")
        rel = child.attrib.get("rel", "alternate")
        if href and rel in {"alternate", ""}:
            return href
    return None


def parse_feed(xml_bytes: bytes, source: dict[str, Any]) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_bytes)
    items = [n for n in root.iter() if _local_name(n.tag) in {"item", "entry"}]
    records: list[dict[str, Any]] = []

    for item in items:
        title = normalize_whitespace(_child_text(item, "title") or "")
        link = canonicalize_url(_entry_link(item))
        description = _child_text(item, "description", "summary", "content", "encoded") or ""
        content = strip_html(description)
        published_raw = _child_text(item, "pubDate", "published", "updated", "date")
        published_at = parse_rss_date(published_raw)

        if not title:
            continue
        if not content:
            # Bazı RSS akışları yalnızca başlık verir. Eğitim için başlığı içerik olarak kopyalamıyoruz;
            # kayıt toplansın fakat etiketleyici bunun kısa olduğunu görebilsin.
            content = title

        record = {
            "id": stable_news_id(source["id"], link, title, published_at),
            "title": title,
            "content": content,
            "source": source["name"],
            "source_id": source["id"],
            "source_category": source.get("source_category"),
            "suggested_primary_category": source.get("suggested_primary_category"),
            "url": link,
            "published_at": published_at,
            "collected_at": utc_now_iso(),
            "collection_method": "rss",
            "taxonomy_version": "1.0",
            "label_status": "unlabeled",
        }
        record["content_hash"] = content_hash(record["title"], record["content"])
        records.append(record)

    return records
