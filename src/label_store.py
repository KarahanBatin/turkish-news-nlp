"""Gerçek RSS haberlerinin insan eliyle etiketlenmesi için veri erişim katmanı."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from src.news_utils import utc_now_iso


class LabelStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.raw_path = root / "data" / "raw" / "news.jsonl"
        self.labeled_path = root / "data" / "labeled" / "news.jsonl"
        self.skipped_path = root / "data" / "review" / "skipped.jsonl"
        self.actions_path = root / "data" / "review" / "actions_log.jsonl"
        self.categories_path = root / "config" / "categories.json"
        for path in [self.raw_path, self.labeled_path, self.skipped_path, self.actions_path]:
            path.parent.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _read_jsonl(path: Path) -> list[dict[str, Any]]:
        if not path.exists():
            return []
        rows: list[dict[str, Any]] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return rows

    @staticmethod
    def _append_jsonl(path: Path, record: dict[str, Any]) -> None:
        with path.open("a", encoding="utf-8", newline="\n") as file:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    @staticmethod
    def _rewrite_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
        text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
        path.write_text(text, encoding="utf-8")

    def categories(self) -> list[dict[str, str]]:
        data = json.loads(self.categories_path.read_text(encoding="utf-8"))
        return data["categories"]

    def category_codes(self) -> set[str]:
        return {category["code"] for category in self.categories()}

    def raw_rows(self) -> list[dict[str, Any]]:
        return self._read_jsonl(self.raw_path)

    def labeled_rows(self) -> list[dict[str, Any]]:
        return self._read_jsonl(self.labeled_path)

    def skipped_rows(self) -> list[dict[str, Any]]:
        return self._read_jsonl(self.skipped_path)

    def action_rows(self) -> list[dict[str, Any]]:
        return self._read_jsonl(self.actions_path)

    def completed_ids(self) -> set[str]:
        return {str(x.get("id")) for x in self.labeled_rows()} | {str(x.get("id")) for x in self.skipped_rows()}

    def get_raw(self, record_id: str) -> dict[str, Any] | None:
        for row in self.raw_rows():
            if str(row.get("id")) == str(record_id):
                return row
        return None

    def next_unlabeled(self) -> dict[str, Any] | None:
        completed = self.completed_ids()
        for row in self.raw_rows():
            if str(row.get("id")) not in completed:
                return row
        return None

    def _validate_topics(self, main_topics: list[str], labels: list[str]) -> tuple[list[str], list[str]]:
        valid = self.category_codes()
        main_topics = list(dict.fromkeys(main_topics))
        labels = list(dict.fromkeys(labels))
        if not 1 <= len(main_topics) <= 2:
            raise ValueError("Bir haber için 1 veya 2 ana konu seçilmelidir")
        if any(topic not in valid for topic in main_topics):
            raise ValueError("Geçersiz ana konu")
        if any(label not in valid for label in labels):
            raise ValueError("Geçersiz ilişkili kategori")
        for topic in main_topics:
            if topic not in labels:
                labels.append(topic)
        return main_topics, labels

    def save_label(self, record_id: str, main_topics: list[str], labels: list[str]) -> dict[str, Any]:
        main_topics, labels = self._validate_topics(main_topics, labels)
        if str(record_id) in self.completed_ids():
            raise ValueError("Bu haber daha önce işlenmiş")
        raw = self.get_raw(record_id)
        if raw is None:
            raise ValueError("Ham haber bulunamadı")

        topic_mode = "single" if len(main_topics) == 1 else "mixed"
        result = {
            "id": raw["id"],
            "title": raw["title"],
            "content": raw["content"],
            "source": raw["source"],
            "published_at": raw.get("published_at"),
            "url": raw.get("url"),
            "topic_mode": topic_mode,
            "main_topics": main_topics,
            "primary_category": main_topics[0] if topic_mode == "single" else None,
            "labels": labels,
            "taxonomy_version": "1.4",
            "label_status": "human",
            "labeled_at": utc_now_iso(),
            "source_id": raw.get("source_id"),
            "source_category": raw.get("source_category"),
            "suggested_primary_category": raw.get("suggested_primary_category"),
        }
        self._append_jsonl(self.labeled_path, result)
        self._append_jsonl(self.actions_path, {"action": "label", "id": raw["id"], "at": utc_now_iso()})
        return result

    def skip(self, record_id: str, reason: str | None = None) -> dict[str, Any]:
        if str(record_id) in self.completed_ids():
            raise ValueError("Bu haber daha önce işlenmiş")
        raw = self.get_raw(record_id)
        if raw is None:
            raise ValueError("Ham haber bulunamadı")
        result = {
            "id": raw["id"],
            "title": raw["title"],
            "source": raw["source"],
            "url": raw.get("url"),
            "reason": reason.strip() if isinstance(reason, str) and reason.strip() else "manual_skip",
            "skipped_at": utc_now_iso(),
        }
        self._append_jsonl(self.skipped_path, result)
        self._append_jsonl(self.actions_path, {"action": "skip", "id": raw["id"], "at": utc_now_iso()})
        return result

    def _remove_last_by_id(self, path: Path, record_id: str) -> dict[str, Any]:
        rows = self._read_jsonl(path)
        idx = next((i for i in range(len(rows) - 1, -1, -1) if str(rows[i].get("id")) == record_id), None)
        if idx is None:
            raise ValueError("Geri alınacak kayıt bulunamadı")
        removed = rows.pop(idx)
        self._rewrite_jsonl(path, rows)
        return removed

    def undo_last(self) -> dict[str, Any]:
        actions = self.action_rows()
        if not actions:
            raise ValueError("Geri alınacak işlem yok")
        last = actions[-1]
        action = last.get("action")
        record_id = str(last.get("id"))
        if action == "label":
            removed = self._remove_last_by_id(self.labeled_path, record_id)
        elif action == "skip":
            removed = self._remove_last_by_id(self.skipped_path, record_id)
        else:
            raise ValueError("Bilinmeyen işlem türü")
        actions.pop()
        self._rewrite_jsonl(self.actions_path, actions)
        return {"action": action, "id": record_id, "record": removed}

    def stats(self) -> dict[str, Any]:
        raw = self.raw_rows()
        labeled = self.labeled_rows()
        skipped = self.skipped_rows()
        completed = {str(x.get("id")) for x in labeled} | {str(x.get("id")) for x in skipped}
        primary_counts = Counter(row.get("primary_category") for row in labeled if row.get("primary_category"))
        main_topic_counts = Counter(
            topic
            for row in labeled
            for topic in (row.get("main_topics") or ([row.get("primary_category")] if row.get("primary_category") else []))
        )
        mixed_total = sum(1 for row in labeled if row.get("topic_mode") == "mixed" or len(row.get("main_topics") or []) == 2)
        actions = self.action_rows()
        return {
            "raw_total": len(raw),
            "labeled_total": len(labeled),
            "skipped_total": len(skipped),
            "pending_total": sum(1 for row in raw if str(row.get("id")) not in completed),
            "primary_counts": dict(primary_counts),
            "main_topic_counts": dict(main_topic_counts),
            "mixed_total": mixed_total,
            "last_action": actions[-1] if actions else None,
        }
