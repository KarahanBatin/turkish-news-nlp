"""Dosyaya yapıştırılan toplu haber paketlerini veri setine aktarır.

Kullanım:
    python3 src/import_inbox.py

Varsayılan olarak data/import/inbox altındaki .txt dosyalarını okur.
Aynı dosyaya yeni paketler ekleyip komutu tekrar çalıştırabilirsin.
Önceden eklenen kayıtlar başlık/URL kontrolü ile atlanır.
Bozuk tek bir paket diğer sağlam paketlerin eklenmesini engellemez.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.label_store import LabelStore
from src.package_parser import HEADER, parse_package_text

INBOX = ROOT / "data" / "import" / "inbox"
REPORTS = ROOT / "data" / "import" / "reports"


def is_duplicate_error(message: str) -> bool:
    lowered = message.casefold()
    return "daha önce veri setine eklenmiş" in lowered or "aynı başlıklı kayıt zaten var" in lowered


def split_raw_packages(text: str) -> list[str]:
    """Bir dosyadaki paket bloklarını birbirinden ayırır."""
    if HEADER not in text:
        return []
    parts = text.replace("\r\n", "\n").replace("\r", "\n").split(HEADER)[1:]
    return [HEADER + part for part in parts if part.strip()]


def import_file(path: Path, store: LabelStore) -> dict:
    text = path.read_text(encoding="utf-8-sig")
    raw_packages = split_raw_packages(text)
    result = {
        "file": path.name,
        "packages": len(raw_packages),
        "imported": 0,
        "duplicates": 0,
        "errors": [],
    }

    for index, raw_package in enumerate(raw_packages, start=1):
        try:
            parsed = parse_package_text(raw_package)
            if len(parsed) != 1:
                raise ValueError("Paket ayrıştırılamadı")
            package = parsed[0]
            store.add_package_labeled(**package)
            result["imported"] += 1
        except ValueError as exc:
            message = str(exc)
            if is_duplicate_error(message):
                result["duplicates"] += 1
            else:
                result["errors"].append({"package": index, "error": message})
        except Exception as exc:
            result["errors"].append({"package": index, "error": f"Beklenmeyen hata: {exc}"})
    return result


def main() -> int:
    inbox = INBOX
    reports = REPORTS
    inbox.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    store = LabelStore(ROOT)

    files = sorted(p for p in inbox.glob("*.txt") if p.is_file())
    if not files:
        print("İçe aktarılacak .txt dosyası bulunamadı.")
        print(f"Dosyalarını buraya koy: {inbox.relative_to(ROOT)}")
        return 0

    print(f"Bulunan dosya sayısı: {len(files)}\n")
    all_results = []
    for path in files:
        result = import_file(path, store)
        all_results.append(result)
        print(f"[{path.name}]")
        print(f"  Paket       : {result['packages']}")
        print(f"  Yeni eklendi: {result['imported']}")
        print(f"  Tekrar      : {result['duplicates']}")
        print(f"  Hata        : {len(result['errors'])}")
        for err in result["errors"][:10]:
            print(f"    - Paket {err.get('package')}: {err['error']}")
        if len(result["errors"]) > 10:
            print(f"    ... ve {len(result['errors']) - 10} hata daha")
        print()

    totals = {
        "packages": sum(r["packages"] for r in all_results),
        "imported": sum(r["imported"] for r in all_results),
        "duplicates": sum(r["duplicates"] for r in all_results),
        "errors": sum(len(r["errors"]) for r in all_results),
    }
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = reports / f"import_report_{timestamp}.json"
    report_path.write_text(
        json.dumps({"summary": totals, "files": all_results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("--- TOPLAM ---")
    print(f"Paket       : {totals['packages']}")
    print(f"Yeni eklendi: {totals['imported']}")
    print(f"Tekrar      : {totals['duplicates']}")
    print(f"Hata        : {totals['errors']}")
    print(f"Rapor       : {report_path.relative_to(ROOT)}")
    print("\nAynı TXT dosyasının en altına yeni paketler ekleyip bu komutu tekrar çalıştırabilirsin.")
    return 1 if totals["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
