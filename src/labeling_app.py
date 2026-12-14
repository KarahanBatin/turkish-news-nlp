"""Sadece gerçek RSS haberlerini insan eliyle etiketlemek için yerel web uygulaması."""
from __future__ import annotations

import json
import mimetypes
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.label_store import LabelStore

HOST = "127.0.0.1"
PORT = 8000
STORE = LabelStore(ROOT)
WEB_DIR = ROOT / "web"


class Handler(BaseHTTPRequestHandler):
    server_version = "TurkishNewsNLPLabeler/0.7"

    def log_message(self, fmt: str, *args) -> None:
        print(f"[labeler] {self.address_string()} - {fmt % args}")

    def send_json(self, payload, status: int = 200) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def serve_file(self, path: Path, content_type: str | None = None) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(404)
            return
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type or mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            return self.serve_file(WEB_DIR / "labeler.html", "text/html; charset=utf-8")
        if path == "/api/state":
            return self.send_json({"article": STORE.next_unlabeled(), "categories": STORE.categories(), "stats": STORE.stats()})
        if path == "/api/stats":
            return self.send_json(STORE.stats())
        self.send_error(404)

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            body = self._read_body()
            if path == "/api/label":
                saved = STORE.save_label(
                    record_id=str(body.get("id", "")),
                    main_topics=list(body.get("main_topics") or []),
                    labels=list(body.get("labels") or []),
                )
                return self.send_json({"ok": True, "saved": saved, "stats": STORE.stats()})
            if path == "/api/skip":
                skipped = STORE.skip(str(body.get("id", "")), body.get("reason"))
                return self.send_json({"ok": True, "skipped": skipped, "stats": STORE.stats()})
            if path == "/api/undo":
                undone = STORE.undo_last()
                return self.send_json({"ok": True, "undone": undone, "stats": STORE.stats()})
            self.send_error(404)
        except (ValueError, json.JSONDecodeError) as exc:
            return self.send_json({"ok": False, "error": str(exc)}, 400)
        except Exception as exc:
            return self.send_json({"ok": False, "error": f"Beklenmeyen hata: {exc}"}, 500)


def main() -> int:
    if not (ROOT / "data" / "raw" / "news.jsonl").exists():
        print("Ham veri bulunamadı: data/raw/news.jsonl")
        print("Önce: python3 src/collect_rss.py")
        return 2
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}"
    print(f"Etiketleme uygulaması çalışıyor: {url}")
    print("Durdurmak için Ctrl+C")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEtiketleme uygulaması durduruldu.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
