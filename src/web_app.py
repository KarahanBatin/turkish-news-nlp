"""v3.1 yerel haber analiz web arayüzü.

Kullanım:
    python3 src/web_app.py

Tarayıcı otomatik açılır. Sunucu yalnızca localhost üzerinde çalışır.
"""
from __future__ import annotations

import json
import mimetypes
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.ml_pipeline import load_model_bundle, predict_text

WEB_ROOT = ROOT / "web"
INDEX_PATH = WEB_ROOT / "model_tester.html"
HOST = "127.0.0.1"
DEFAULT_PORT = 8001

_bundle = None
_bundle_error: str | None = None
_bundle_lock = threading.Lock()


def get_bundle():
    global _bundle, _bundle_error
    if _bundle is not None:
        return _bundle
    with _bundle_lock:
        if _bundle is not None:
            return _bundle
        try:
            _bundle = load_model_bundle()
            _bundle_error = None
            return _bundle
        except Exception as exc:  # kullanıcıya anlaşılır durum döndürmek için
            _bundle_error = str(exc)
            raise


def model_status() -> dict:
    try:
        bundle = get_bundle()
    except Exception:
        return {
            "ready": False,
            "message": _bundle_error or "Model yüklenemedi.",
            "train_command": "python3 src/train_model.py",
        }
    meta = bundle.metadata or {}
    return {
        "ready": True,
        "message": "Model hazır",
        "model_version": meta.get("model_version", "3.0"),
        "trained_at": meta.get("trained_at"),
        "training_records": meta.get("training_records"),
        "algorithm": meta.get("algorithm"),
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "TurkishNewsNLP/3.1"

    def log_message(self, fmt: str, *args) -> None:
        # Konsolu gereksiz istek kayıtlarıyla doldurma.
        return

    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = path.read_bytes()
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if content_type.startswith("text/"):
            content_type += "; charset=utf-8"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        route = urlparse(self.path).path
        if route in ("/", "/index.html"):
            self._send_file(INDEX_PATH)
            return
        if route == "/api/status":
            self._send_json(model_status())
            return
        if route.startswith("/web/"):
            rel = route.removeprefix("/web/")
            target = (WEB_ROOT / rel).resolve()
            try:
                target.relative_to(WEB_ROOT.resolve())
            except ValueError:
                self.send_error(HTTPStatus.FORBIDDEN)
                return
            self._send_file(target)
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        route = urlparse(self.path).path
        if route != "/api/predict":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 1_000_000:
                raise ValueError("Geçersiz istek boyutu.")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            text = payload.get("text", "")
            if not isinstance(text, str):
                raise ValueError("Metin geçersiz.")
            bundle = get_bundle()
            result = predict_text(text, bundle)
            self._send_json({"ok": True, "result": result})
        except FileNotFoundError as exc:
            self._send_json(
                {
                    "ok": False,
                    "error": str(exc),
                    "hint": "Önce modeli eğit: python3 src/train_model.py",
                },
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
        except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            self._send_json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json(
                {"ok": False, "error": f"Beklenmeyen hata: {exc}"},
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )


def find_free_port(start: int = DEFAULT_PORT, attempts: int = 20) -> int:
    import socket

    for port in range(start, start + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((HOST, port))
            except OSError:
                continue
            return port
    raise RuntimeError("Uygun yerel port bulunamadı.")


def main() -> int:
    if not INDEX_PATH.exists():
        print(f"Web arayüzü bulunamadı: {INDEX_PATH}")
        return 1

    port = find_free_port()
    url = f"http://{HOST}:{port}/"
    server = ThreadingHTTPServer((HOST, port), Handler)

    print("--- Haber Analiz Sitesi v3.1 ---")
    print(f"Adres: {url}")
    status = model_status()
    if status["ready"]:
        print("Model: hazır")
    else:
        print("Model: hazır değil")
        print("Önce çalıştır: python3 src/train_model.py")
    print("Siteyi kapatmak için bu pencereyi kapatabilir veya Ctrl+C kullanabilirsin.")

    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
