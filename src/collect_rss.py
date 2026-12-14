"""Yapılandırılmış RSS kaynaklarından ham Türkçe haber toplar.

Kullanım:
    python3 src/collect_rss.py
    python3 src/collect_rss.py --source trt_economy
    python3 src/collect_rss.py --limit-per-feed 20
    python3 src/collect_rss.py --dry-run
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.news_utils import canonicalize_url, normalize_title
from src.rss_parser import parse_feed

CONFIG_PATH = ROOT / "config" / "rss_sources.json"
DEFAULT_OUTPUT = ROOT / "data" / "raw" / "news.jsonl"
USER_AGENT = "TurkishNewsNLP/0.2 (local educational NLP dataset builder)"


def load_config() -> dict[str, Any]:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def load_existing(path: Path) -> tuple[set[str], set[str], set[str], set[str]]:
    ids: set[str] = set()
    urls: set[str] = set()
    hashes: set[str] = set()
    titles: set[str] = set()
    if not path.exists():
        return ids, urls, hashes, titles
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get("id"):
            ids.add(str(record["id"]))
        if record.get("url"):
            urls.add(canonicalize_url(record["url"]) or record["url"])
        if record.get("content_hash"):
            hashes.add(record["content_hash"])
        if record.get("title"):
            titles.add(normalize_title(record["title"]))
    return ids, urls, hashes, titles


def fetch(url: str, timeout: int = 20) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def main() -> int:
    parser = argparse.ArgumentParser(description="RSS üzerinden ham haber toplayıcı")
    parser.add_argument("--source", help="Sadece belirtilen source id çalıştırılır")
    parser.add_argument("--limit-per-feed", type=int, default=100, help="Kaynak başına en fazla işlenecek kayıt")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--dry-run", action="store_true", help="Dosyaya yazmadan sonucu göster")
    args = parser.parse_args()

    config = load_config()
    sources = [s for s in config["sources"] if s.get("enabled", True)]
    if args.source:
        sources = [s for s in sources if s["id"] == args.source]
        if not sources:
            print(f"Kaynak bulunamadı veya devre dışı: {args.source}")
            return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    ids, urls, hashes, titles = load_existing(args.output)
    new_records: list[dict[str, Any]] = []

    print(f"Aktif kaynak sayısı: {len(sources)}")
    for source in sources:
        print(f"\n[{source['id']}] {source['feed_url']}")
        try:
            xml_bytes = fetch(source["feed_url"])
            records = parse_feed(xml_bytes, source)[: max(args.limit_per_feed, 0)]
        except (urllib.error.URLError, TimeoutError, ValueError, Exception) as exc:
            print(f"  HATA: {type(exc).__name__}: {exc}")
            continue

        added = 0
        duplicate = 0
        for record in records:
            url = canonicalize_url(record.get("url"))
            title_key = normalize_title(record["title"])
            is_duplicate = (
                record["id"] in ids
                or (url is not None and url in urls)
                or record["content_hash"] in hashes
                or title_key in titles
            )
            if is_duplicate:
                duplicate += 1
                continue

            new_records.append(record)
            ids.add(record["id"])
            if url:
                urls.add(url)
            hashes.add(record["content_hash"])
            titles.add(title_key)
            added += 1

        print(f"  RSS kayıtları: {len(records)} | yeni: {added} | tekrar: {duplicate}")

    if args.dry_run:
        print(f"\nDRY RUN: {len(new_records)} yeni kayıt bulundu, dosyaya yazılmadı.")
        return 0

    if new_records:
        with args.output.open("a", encoding="utf-8", newline="\n") as file:
            for record in new_records:
                file.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"\nToplam yeni kayıt: {len(new_records)}")
    print(f"Ham veri dosyası : {args.output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
