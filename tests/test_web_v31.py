from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_web_assets_exist():
    html = ROOT / "web" / "model_tester.html"
    server = ROOT / "src" / "web_app.py"
    bat = ROOT / "MODEL_SITESINI_AC.bat"
    assert html.exists()
    assert server.exists()
    assert bat.exists()


def test_html_has_expected_controls():
    html = (ROOT / "web" / "model_tester.html").read_text(encoding="utf-8")
    assert 'id="text"' in html
    assert 'id="analyze"' in html
    assert '/api/predict' in html
    assert 'Kategori skorları' in html


def test_server_localhost_only():
    source = (ROOT / "src" / "web_app.py").read_text(encoding="utf-8")
    assert 'HOST = "127.0.0.1"' in source
