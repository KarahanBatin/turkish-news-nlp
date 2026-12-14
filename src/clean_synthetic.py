"""Ham sentetik veri dosyasını değiştirmeden güvenli bir temiz kopya üretir."""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.synthetic_data import (
    CLEAN_MANIFEST_PATH,
    CLEAN_REPORT_PATH,
    CLEAN_SYNTHETIC_PATH,
    NEAR_DUPLICATE_REPORT_PATH,
    REJECTED_SYNTHETIC_PATH,
    SYNTHETIC_PATH,
    canonical_simple_record,
    file_sha256,
    find_near_duplicates,
    normalize_for_duplicate,
    word_count,
    write_jsonl,
)


@dataclass
class CleanStats:
    total: int = 0
    kept: int = 0
    rejected: int = 0
    parse_errors: int = 0
    exact_duplicates: int = 0
    invalid_records: int = 0
    safely_fixed: int = 0
    very_short: int = 0
    short: int = 0
    near_duplicates: int = 0


def clean_file(
    source: Path = SYNTHETIC_PATH,
    clean_path: Path = CLEAN_SYNTHETIC_PATH,
    rejected_path: Path = REJECTED_SYNTHETIC_PATH,
    report_path: Path = CLEAN_REPORT_PATH,
    manifest_path: Path = CLEAN_MANIFEST_PATH,
    near_report_path: Path = NEAR_DUPLICATE_REPORT_PATH,
) -> CleanStats:
    if not source.exists():
        raise FileNotFoundError(source)

    original_hash = file_sha256(source)
    original_size = source.stat().st_size
    stats = CleanStats()
    clean_rows: list[dict] = []
    clean_source_lines: list[int] = []
    rejected_rows: list[dict] = []
    seen: dict[str, int] = {}

    # Okuma dışında kaynak dosyaya hiçbir yazma işlemi yapılmaz.
    with source.open("r", encoding="utf-8-sig", newline=None) as f:
        for line_no, raw_line in enumerate(f, 1):
            raw_line = raw_line.rstrip("\r\n")
            if not raw_line.strip():
                continue
            stats.total += 1
            try:
                raw = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                stats.rejected += 1
                stats.parse_errors += 1
                rejected_rows.append(
                    {
                        "source_line": line_no,
                        "reason": f"JSON bozuk: {exc}",
                        "raw_line": raw_line,
                    }
                )
                continue

            canonical, errors, warnings, changed = canonical_simple_record(raw)
            if canonical is None:
                stats.rejected += 1
                stats.invalid_records += 1
                rejected_rows.append(
                    {
                        "source_line": line_no,
                        "reason": "; ".join(errors),
                        "raw_record": raw,
                    }
                )
                continue

            key = normalize_for_duplicate(canonical["text"])
            if key in seen:
                stats.rejected += 1
                stats.exact_duplicates += 1
                rejected_rows.append(
                    {
                        "source_line": line_no,
                        "reason": f"birebir/normalize tekrar; ilk kayıt satır {seen[key]}",
                        "raw_record": raw,
                    }
                )
                continue

            seen[key] = line_no
            wc = word_count(canonical["text"])
            if wc < 20:
                stats.very_short += 1
            elif wc < 40:
                stats.short += 1
            if changed:
                stats.safely_fixed += 1
            clean_rows.append(canonical)
            clean_source_lines.append(line_no)
            stats.kept += 1

    # Yakın benzerlikler otomatik silinmez; sadece raporlanır.
    near_pairs = find_near_duplicates(clean_rows)
    stats.near_duplicates = len(near_pairs)

    write_jsonl(clean_path, clean_rows)
    write_jsonl(rejected_path, rejected_rows)

    near_report_path.parent.mkdir(parents=True, exist_ok=True)
    with near_report_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("Yakın benzerlikler otomatik silinmedi. İnceleme amaçlı rapordur.\n")
        f.write(f"Toplam yakın çift: {len(near_pairs)}\n\n")
        for i, j, score in near_pairs[:2000]:
            f.write(
                f"kaynak satır {clean_source_lines[i]} <-> {clean_source_lines[j]} | Jaccard={score:.2f}\n"
            )
        if len(near_pairs) > 2000:
            f.write(f"... {len(near_pairs) - 2000} çift daha\n")

    # Kaynak dosyanın temizleme sırasında değişmediğini garanti et.
    after_hash = file_sha256(source)
    after_size = source.stat().st_size
    if after_hash != original_hash or after_size != original_size:
        raise RuntimeError("GÜVENLİK HATASI: kaynak sentetik dosya işlem sırasında değişti")

    manifest = {
        "version": "2.9",
        "source_path": str(source.relative_to(ROOT)) if source.is_relative_to(ROOT) else str(source),
        "source_sha256": original_hash,
        "source_size_bytes": original_size,
        "clean_path": str(clean_path.relative_to(ROOT)) if clean_path.is_relative_to(ROOT) else str(clean_path),
        "total_records": stats.total,
        "kept_records": stats.kept,
        "rejected_records": stats.rejected,
        "parse_errors": stats.parse_errors,
        "exact_duplicates_removed": stats.exact_duplicates,
        "invalid_records_removed": stats.invalid_records,
        "safely_fixed_records": stats.safely_fixed,
        "very_short_kept": stats.very_short,
        "short_kept": stats.short,
        "near_duplicate_pairs_reported": stats.near_duplicates,
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report_lines = [
        "--- Sentetik Veri Temizleme v2.9 ---",
        f"Kaynak dosya             : {manifest['source_path']}",
        "Kaynak dosya değiştirildi: HAYIR",
        f"Toplam kayıt             : {stats.total}",
        f"Temiz dosyaya alınan     : {stats.kept}",
        f"Reddedilen               : {stats.rejected}",
        f"  JSON bozuk             : {stats.parse_errors}",
        f"  Birebir/normalize tekrar: {stats.exact_duplicates}",
        f"  Geçersiz kayıt/kategori : {stats.invalid_records}",
        f"Güvenle normalize edilen : {stats.safely_fixed}",
        f"20 kelimeden kısa, KORUNDU: {stats.very_short}",
        f"20-39 kelime, KORUNDU      : {stats.short}",
        f"Yakın benzer çift, SİLİNMEDİ: {stats.near_duplicates}",
        "",
        "Oluşan dosyalar:",
        f"  {clean_path.relative_to(ROOT) if clean_path.is_relative_to(ROOT) else clean_path}",
        f"  {rejected_path.relative_to(ROOT) if rejected_path.is_relative_to(ROOT) else rejected_path}",
        f"  {near_report_path.relative_to(ROOT) if near_report_path.is_relative_to(ROOT) else near_report_path}",
        f"  {manifest_path.relative_to(ROOT) if manifest_path.is_relative_to(ROOT) else manifest_path}",
        "",
        "Not: Bilinmeyen kategoriler tahmin edilmez. Yakın benzerlikler yanlış pozitif riski nedeniyle otomatik silinmez.",
    ]
    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    return stats


def main() -> int:
    try:
        stats = clean_file()
    except FileNotFoundError:
        print("Sentetik kaynak dosya bulunamadı:", SYNTHETIC_PATH)
        return 1
    except RuntimeError as exc:
        print(str(exc))
        return 2

    print("--- Sentetik Veri Temizleme v2.9 ---")
    print("ORİJİNAL DOSYA DEĞİŞTİRİLMEDİ:")
    print("  data/labeled/SENTETIK_HABERLER.jsonl")
    print(f"Toplam kayıt              : {stats.total}")
    print(f"Temiz dosyaya alınan      : {stats.kept}")
    print(f"Reddedilen                : {stats.rejected}")
    print(f"  JSON bozuk              : {stats.parse_errors}")
    print(f"  Birebir/normalize tekrar: {stats.exact_duplicates}")
    print(f"  Geçersiz kayıt/kategori : {stats.invalid_records}")
    print(f"Güvenle düzeltilen        : {stats.safely_fixed}")
    print(f"<20 kelime, korundu       : {stats.very_short}")
    print(f"20-39 kelime, korundu     : {stats.short}")
    print(f"Yakın benzer, silinmedi   : {stats.near_duplicates}")
    print("\nTemiz eğitim kaynağı:")
    print("  data/processed/SENTETIK_HABERLER_TEMIZ.jsonl")
    print("Reddedilen kayıtlar:")
    print("  data/processed/SENTETIK_HABERLER_REDDEDILEN.jsonl")
    print("\nSonraki kontrol:")
    print("  python3 src/validate_synthetic.py --clean")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
