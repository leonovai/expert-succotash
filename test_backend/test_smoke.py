import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "tests"

COMMON = ["initJsPsych(", 'src="/static/api.js"', "saveResult(", 'id="cur"', 'id="tot"']


def read(page: str) -> str:
    return (PAGES / page).read_text(encoding="utf-8")


def test_common_requirements():
    for page in ("reaction-time.html", "n-back.html", "digit-span.html"):
        html = read(page)
        for token in COMMON:
            assert token in html, f"{page}: missing {token!r}"


def test_reaction_time_has_enough_test_trials():
    m = re.search(r"const TEST\s*=\s*(\d+);", read("reaction-time.html"))
    assert m and int(m.group(1)) >= 20


def test_reaction_time_tracks_rt_and_premature():
    html = read("reaction-time.html")
    assert "performance.now() - window._startTime" in html
    assert "premature_tap" in html


def test_nback_has_enough_test_trials():
    m = re.search(r"const TEST_TRIALS\s*=\s*(\d+);", read("n-back.html"))
    assert m and int(m.group(1)) >= 20


def test_nback_sets_start_time():
    assert "window._startTime = performance.now()" in read("n-back.html")


def test_digit_span_uses_conditional_stop():
    html = read("digit-span.html")
    assert "conditional_function" in html
    assert re.search(r"const MAX_LENGTH\s*=\s*9;", html)


def test_api_js_targets_backend():
    js = (ROOT / "static" / "api.js").read_text(encoding="utf-8")
    assert "/api/results" in js
    assert "fetch(" in js
