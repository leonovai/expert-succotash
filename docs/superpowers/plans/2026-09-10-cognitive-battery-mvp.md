# Cognitive Battery — Vertical MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the core loop work end-to-end — run a test in the browser (Reaction Time, N-Back, Digit Span), save the score to SQLite via FastAPI, and view per-test history as a Chart.js line chart — using only `uv` for setup and execution (no Docker).

**Architecture:** FastAPI app package (`app/`) with a stdlib-sqlite3 persistence layer, a test registry, REST API for results, Jinja2 dashboard + history pages, and shared static assets. The three test pages are static HTML using jsPsych 8.2.3 (served at `/tests/{name}`); each calls a shared `saveResult()` helper on completion. DB schema matches `docs/ARCHITECTURE.md` (users/sessions tables included now, seeded with a `local` user id=1) so Phase 3 auth adds zero migrations.

**Tech Stack:** Python ≥3.14 · FastAPI + uvicorn (via `uv`) · Jinja2 · stdlib sqlite3 · Chart.js 4 (CDN, history page) · jsPsych 8.2.3 (CDN, test pages) · pytest + httpx (FastAPI TestClient)

**Spec:** [`docs/superpowers/specs/2026-09-10-cognitive-battery-mvp-design.md`](../specs/2026-09-10-cognitive-battery-mvp-design.md) — binding authority; all R1–R10 rulings live there. Resolve any conflict between this plan and the spec IN FAVOR OF THE SPEC, then record a ruling.

## Global Constraints

- Python >= 3.14 (pinned by `.python-version`); everything via `uv`. **No Docker, no compose, no Dockerfile.**
- Runtime deps only: `fastapi`, `uvicorn`, `jinja2`. Dev deps only: `pytest`, `httpx`.
- Entry point: `uv run uvicorn app.main:app --host 0.0.0.0 --port 9977`. Tests: `uv run pytest` (must pass).
- API contract verbatim:
  - `POST /api/results` body `{"test": str, "score": float, "details": {} (optional)}` → `201 {"id", "created_at"}`; `422` if test ∉ TEST_REGISTRY, score not finite, or bad body.
  - `GET /api/results?test=<name>` → `{"results": [{"id", "test", "score", "details", "created_at"}...]}` newest first, limit 100. Unknown `test` → 422.
- Every test page must include `<script src="/static/api.js"></script>` (absolute path) and call `saveResult(test, score, details)` exactly once from its completion path.
- DB: `LOCAL_USER_ID = 1`, seeded `local` user, `INSERT OR IGNORE`. All MVP writes use user 1.
- jsPsych 8.2.3 + plugins via unpkg CDN (do not vendor). Chart.js 4.4.1 via jsDelivr CDN.
- Python tests in `test_backend/` (pytest `testpaths` + `pythonpath = ["."]`). HTML test pages stay in `tests/`.
- Work on feature branch `mvp-results`. Commit after every task with the exact messages below. Do not push.
- Task 7 only: update README, then run full verification (pytest + live uvicorn + curl).
- Test page static smoke assertions (test_backend/test_smoke.py) per page:
  - all pages: `initJsPsych(` present, `src="/static/api.js"` present, `saveResult(` present, `id="cur"` present, `id="tot"` present.
  - reaction-time: `const TEST\s*=\s*(\d+);` ≥ 20; `performance.now() - window._startTime` present; `premature_tap` present.
  - n-back: `const TEST_TRIALS\s*=\s*(\d+);` ≥ 20; `window._startTime = performance.now()` present.
  - digit-span: `conditional_function` present; `const MAX_LENGTH\s*=\s*9;` present.

## File Structure

| File | Responsibility |
|---|---|
| `pyproject.toml` | deps, pytest config (`testpaths`, `pythonpath`) |
| `.gitignore` | add `data/`, `__pycache__/`, `.pytest_cache/`, `.superpowers/` |
| `app/__init__.py` | package marker (empty) |
| `app/db.py` | sqlite3 connect/init, `save_result`, `get_results`, `get_db` FastAPI dependency |
| `app/registry.py` | `TEST_REGISTRY`, `is_known_test` (single source of truth) |
| `app/api.py` | `POST/GET /api/results` |
| `app/pages.py` | `GET /` dashboard, `GET /history/{test}` (Jinja2) |
| `app/main.py` | `create_app()` factory, lifespan DB init, static mounts, router include |
| `templates/base.html` | shared layout (header nav, `.container`) |
| `templates/index.html` | dashboard: test cards + recent results |
| `templates/history.html` | per-test stats + Chart.js line chart + table |
| `static/style.css` | shared styles for base/index/history |
| `static/api.js` | `saveResult(test, score, details)` fetch helper |
| `tests/digit-span.html` | new test page (Task 6) |
| `tests/reaction-time.html`, `tests/n-back.html` | fixed + result-saving (Tasks 4/5) |
| `test_backend/conftest.py` | `client` fixture (TestClient with tmp DB) |
| `test_backend/test_db.py` | db layer unit tests (Task 1) |
| `test_backend/test_api.py` | API tests (Task 2) |
| `test_backend/test_pages.py` | page route tests (Task 3) |
| `test_backend/test_smoke.py` | static HTML smoke checks (Tasks 4–6) |
| `README.md` | accurate implemented-test table + run instructions (Task 7) |
| `main.py`, `tests/index.html` | deleted (stub / replaced by dashboard) |

**Interfaces (task consumers depend on these exact signatures):**

- `app.db`: `connect(db_path: str|Path) -> sqlite3.Connection` (row_factory=Row, PRAGMA foreign_keys=ON, creates parent dirs), `init_db(conn) -> None`, `save_result(conn, test: str, score: float, details: dict|None = None, user_id: int = LOCAL_USER_ID) -> int` (returns row id), `get_results(conn, test: str|None = None, user_id: int = LOCAL_USER_ID, limit: int = 100) -> list[dict]` (keys: id, test, score, details(dict), created_at(str)), `get_db(request) -> Iterator[sqlite3.Connection]` (FastAPI dependency, reads `request.app.state.db_path`, closes conn), `DEFAULT_DB_PATH = <repo>/data/results.db`, `LOCAL_USER_ID = 1`.
- `app.registry`: `TEST_REGISTRY: dict[str, dict]` with keys `reaction-time`, `n-back`, `digit-span`; each value `{"title", "blurb", "metric", "unit", "lower_is_better"}`. `is_known_test(test: str) -> bool`.
- `app.api`: `router` (prefix `/api`), `ResultIn` (pydantic `test: str, score: float, details: dict = Field(default_factory=dict)`).
- `app.pages`: `router`, templates dir `<repo>/templates`.
- `app.main`: `create_app(db_path: str|Path|None = None) -> FastAPI`; module-level `app = create_app()`; mounts `/static` → `static/`, `/tests` → `tests/`.
- `static/api.js`: global `async function saveResult(test, score, details)` → POST `/api/results`, returns json or null on error.

---

### Task 1: Environment + DB layer

**Files:**
- Modify: `pyproject.toml`, `.gitignore`
- Create: `app/__init__.py`, `app/db.py`, `templates/.gitkeep`, `static/.gitkeep`, `test_backend/conftest.py`, `test_backend/test_db.py`
- Delete: `main.py` (stub — entry point becomes `app.main:app`)

**Interfaces:**
- Consumes: nothing (repo-root entry points: `uv sync`, `uv run pytest`).
- Produces: `app.db` API as listed above; pytest fixtures `client` (used by Tasks 2–3).

- [ ] **Step 1: Update `pyproject.toml`** (full replacement):

```toml
[project]
name = "cognitive-battery"
version = "0.2.0"
description = "Self-hosted cognitive test suite: run standardized tests in the browser, store results per user, watch scores change over time."
readme = "README.md"
requires-python = ">=3.14"
dependencies = [
    "fastapi>=0.115",
    "uvicorn[standard]>=0.30",
    "jinja2>=3.1",
]

[dependency-groups]
dev = [
    "pytest>=8.3",
    "httpx>=0.27",
]

[tool.pytest.ini_options]
testpaths = ["test_backend"]
pythonpath = ["."]
```

- [ ] **Step 2: Update `.gitignore`** — replace content with:

```
_ref_docs/
data/
__pycache__/
.pytest_cache/
.superpowers/
```

- [ ] **Step 3: Install deps and create placeholder dirs**

Run: `rm main.py && mkdir -p templates static && touch templates/.gitkeep static/.gitkeep && uv sync`
Expected: uv resolves and installs fastapi/uvicorn/jinja2 + dev deps, writes `uv.lock`.

- [ ] **Step 4: Write the failing DB tests** — `test_backend/test_db.py`:

```python
import pytest

from app import db


@pytest.fixture()
def conn(tmp_path):
    c = db.connect(tmp_path / "test.db")
    db.init_db(c)
    yield c
    c.close()


def test_schema_tables_exist(conn):
    tables = {
        r["name"]
        for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    }
    assert {"users", "sessions", "results"} <= tables


def test_schema_init_idempotent(conn):
    db.init_db(conn)  # second run must not raise
    rows = conn.execute("SELECT COUNT(*) AS n FROM users").fetchone()
    assert rows["n"] == 1


def test_seed_local_user(conn):
    row = conn.execute(
        "SELECT id, username FROM users WHERE username='local'"
    ).fetchone()
    assert row is not None
    assert row["id"] == db.LOCAL_USER_ID


def test_save_and_get_roundtrip(conn):
    row_id = db.save_result(conn, "reaction-time", 245.0)
    results = db.get_results(conn)
    assert len(results) == 1
    r = results[0]
    assert r["id"] == row_id
    assert r["test"] == "reaction-time"
    assert r["score"] == 245.0
    assert "created_at" in r


def test_get_filtered_by_test(conn):
    db.save_result(conn, "reaction-time", 245.0)
    db.save_result(conn, "n-back", 88.0)
    rt = db.get_results(conn, test="reaction-time")
    assert len(rt) == 1 and rt[0]["test"] == "reaction-time"
    assert len(db.get_results(conn, test="n-back")) == 1
    assert len(db.get_results(conn, test="digit-span")) == 0


def test_get_newest_first(conn):
    for score in (300.0, 250.0, 200.0):
        db.save_result(conn, "reaction-time", score)
    scores = [r["score"] for r in db.get_results(conn)]
    assert scores == [200.0, 250.0, 300.0]


def test_details_json_roundtrip(conn):
    details = {"hits": 20, "misses": 5}
    db.save_result(conn, "n-back", 80.0, details)
    r = db.get_results(conn)[0]
    assert r["details"] == details


def test_details_default_empty_dict(conn):
    db.save_result(conn, "digit-span", 6)
    r = db.get_results(conn)[0]
    assert r["details"] == {}
```

- [ ] **Step 5: Run tests to verify they fail**

Run: `uv run pytest test_backend/test_db.py -q`
Expected: FAIL collection — `ModuleNotFoundError: No module named 'app'` (nothing implemented yet).

- [ ] **Step 6: Write minimal implementation** — `app/__init__.py` (empty file) and `app/db.py`:

```python
"""SQLite persistence layer (stdlib sqlite3, sync)."""
from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from fastapi import Request

LOCAL_USER_ID = 1
DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "results.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    email         TEXT UNIQUE,
    password_hash TEXT NOT NULL DEFAULT '',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS sessions (
    id         TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS results (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    test       TEXT NOT NULL,
    score      REAL NOT NULL,
    details    TEXT NOT NULL DEFAULT '{}',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_results_user_test ON results(user_id, test);
CREATE INDEX IF NOT EXISTS idx_sessions_user     ON sessions(user_id);
"""

SEED_USER_SQL = "INSERT OR IGNORE INTO users (id, username, password_hash) VALUES (?, ?, '')"


def connect(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.execute(SEED_USER_SQL, (LOCAL_USER_ID, "local"))
    conn.commit()


def save_result(
    conn: sqlite3.Connection,
    test: str,
    score: float,
    details: dict | None = None,
    user_id: int = LOCAL_USER_ID,
) -> int:
    cur = conn.execute(
        "INSERT INTO results (user_id, test, score, details) VALUES (?, ?, ?, ?)",
        (user_id, test, score, json.dumps(details or {})),
    )
    conn.commit()
    return int(cur.lastrowid)


def get_results(
    conn: sqlite3.Connection,
    test: str | None = None,
    user_id: int = LOCAL_USER_ID,
    limit: int = 100,
) -> list[dict]:
    query = "SELECT id, test, score, details, created_at FROM results WHERE user_id = ?"
    params: list = [user_id]
    if test is not None:
        query += " AND test = ?"
        params.append(test)
    query += " ORDER BY created_at DESC, id DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(query, params).fetchall()
    return [
        {
            "id": r["id"],
            "test": r["test"],
            "score": r["score"],
            "details": json.loads(r["details"] or "{}"),
            "created_at": r["created_at"],
        }
        for r in rows
    ]


def get_db(request: Request) -> Iterator[sqlite3.Connection]:
    conn = connect(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()
```

- [ ] **Step 7: Write `test_backend/conftest.py`** (fixtures for Tasks 2–3):

```python
import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path):
    from app.main import create_app

    app = create_app(db_path=tmp_path / "test.db")
    with TestClient(app) as c:
        yield c
```

- [ ] **Step 8: Run tests to verify they pass**

Run: `uv run pytest test_backend/test_db.py -q`
Expected: 8 passed.

- [ ] **Step 9: Commit**

```bash
git add -A .
git commit -m "feat: add sqlite results storage with seeded local user"
```

---

### Task 2: Results API

**Files:**
- Create: `app/registry.py`, `app/api.py`, `app/main.py`
- Test: `test_backend/test_api.py`

**Interfaces:**
- Consumes: `app.db` (Task 1); mounted dirs `static/`, `templates/`, `tests/` must exist (placeholders from Task 1; `tests/` already exists).
- Produces: `Registry.TEST_REGISTRY`/`is_known_test` (pages task consumes); `app.api.router`; `app.main.create_app()` + module `app` for uvicorn; `client` fixture usable (lifespan initialises DB).

- [ ] **Step 1: Write the failing API tests** — `test_backend/test_api.py` (uses only the `client` fixture from conftest):

```python
def test_post_creates_result(client):
    r = client.post("/api/results", json={"test": "reaction-time", "score": 245.5})
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 1
    assert "created_at" in body


def test_post_with_details(client):
    r = client.post(
        "/api/results",
        json={"test": "n-back", "score": 88.0, "details": {"hits": 20, "misses": 5}},
    )
    assert r.status_code == 201
    got = client.get("/api/results?test=n-back").json()
    assert got["results"][0]["details"] == {"hits": 20, "misses": 5}


def test_post_unknown_test_422(client):
    r = client.post("/api/results", json={"test": "flanker", "score": 50.0})
    assert r.status_code == 422


def test_post_nonfinite_score_422(client):
    r = client.post("/api/results", json={"test": "n-back", "score": float("nan")})
    assert r.status_code == 422


def test_post_missing_fields_422(client):
    assert client.post("/api/results", json={"score": 1.0}).status_code == 422
    assert client.post("/api/results", json={"test": "n-back"}).status_code == 422


def test_get_empty(client):
    assert client.get("/api/results").json() == {"results": []}


def test_get_newest_first(client):
    for s in (300.0, 250.0, 200.0):
        client.post("/api/results", json={"test": "reaction-time", "score": s})
    scores = [r["score"] for r in client.get("/api/results").json()["results"]]
    assert scores == [200.0, 250.0, 300.0]


def test_get_unknown_test_422(client):
    assert client.get("/api/results?test=flanker").status_code == 422
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest test_backend/test_api.py -q`
Expected: FAIL — `ModuleNotFoundError: No module named 'app.api'`.

- [ ] **Step 3: Write minimal implementation** — `app/registry.py`:

```python
"""Single source of truth for test metadata."""

TEST_REGISTRY: dict[str, dict] = {
    "reaction-time": {
        "title": "Reaction Time",
        "blurb": "Sensorimotor processing speed — tap the circle as soon as it turns green.",
        "metric": "Median RT",
        "unit": "ms",
        "lower_is_better": True,
    },
    "n-back": {
        "title": "2-Back",
        "blurb": "Working memory updating — tap MATCH when the letter matches 2 back.",
        "metric": "Accuracy",
        "unit": "%",
        "lower_is_better": False,
    },
    "digit-span": {
        "title": "Digit Span",
        "blurb": "Verbal short-term memory capacity — recall the digit sequences.",
        "metric": "Longest span",
        "unit": "digits",
        "lower_is_better": False,
    },
}


def is_known_test(test: str) -> bool:
    return test in TEST_REGISTRY
```

- [ ] **Step 4: Write `app/api.py`**:

```python
"""REST API: reading and writing results."""
from __future__ import annotations

import math

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from . import db as db_mod
from .registry import is_known_test

router = APIRouter(prefix="/api", tags=["api"])


class ResultIn(BaseModel):
    test: str
    score: float
    details: dict = Field(default_factory=dict)


@router.post("/results", status_code=201)
def create_result(body: ResultIn, db=Depends(db_mod.get_db)):
    if not is_known_test(body.test):
        raise HTTPException(status_code=422, detail=f"Unknown test: {body.test!r}")
    if not math.isfinite(body.score):
        raise HTTPException(status_code=422, detail="score must be a finite number")
    row_id = db_mod.save_result(db, body.test, body.score, body.details)
    row = db.execute("SELECT created_at FROM results WHERE id = ?", (row_id,)).fetchone()
    return {"id": row_id, "created_at": row["created_at"]}


@router.get("/results")
def list_results(
    test: str | None = Query(default=None),
    db=Depends(db_mod.get_db),
):
    if test is not None and not is_known_test(test):
        raise HTTPException(status_code=422, detail=f"Unknown test: {test!r}")
    return {"results": db_mod.get_results(db, test=test)}
```

- [ ] **Step 5: Write `app/main.py`**:

```python
"""FastAPI application factory and uvicorn entry point."""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import api, db, pages

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TESTS_DIR = BASE_DIR / "tests"


def create_app(db_path: str | Path | None = None) -> FastAPI:
    resolved = Path(db_path) if db_path else db.DEFAULT_DB_PATH

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.db_path = resolved
        conn = db.connect(resolved)
        try:
            db.init_db(conn)
        finally:
            conn.close()
        yield

    app = FastAPI(title="Cognitive Battery", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    app.mount("/tests", StaticFiles(directory=TESTS_DIR), name="tests")
    app.include_router(api.router)
    app.include_router(pages.router)
    return app


app = create_app()
```

Note: `pages` is imported before `app/pages.py` exists — the import in Step 5 will fail until Task 3's Step 5 creates it. If `uv run pytest` fails on `app/pages` import after this step, create a minimal `app/pages.py`:

```python
"""HTML pages (Jinja2) — filled in Task 3."""
from fastapi import APIRouter

router = APIRouter()
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `uv run pytest test_backend/test_api.py -q`
Expected: 8 passed.

- [ ] **Step 7: Commit**

```bash
git add app
git commit -m "feat: add /api/results POST and GET endpoints"
```

---

### Task 3: Pages (dashboard, history, static serve)

**Files:**
- Modify: `app/pages.py` (fills the minimal placeholder)
- Create: `templates/base.html`, `templates/index.html`, `templates/history.html`, `static/style.css`, `static/api.js`
- Delete: `tests/index.html` (replaced by `/` dashboard)
- Test: `test_backend/test_pages.py`

**Interfaces:**
- Consumes: `app.db.get_results`, `app.registry.TEST_REGISTRY/is_known_test`, `app.main.create_app`.
- Produces: routes `GET /`, `GET /history/{test}`; shared `static/api.js` `saveResult()` (Tasks 4–6 consume it); `templates/` context contract documented below.

- [ ] **Step 1: Write the failing page tests** — `test_backend/test_pages.py`:

```python
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_200(client):
    r = client.get("/")
    assert r.status_code == 200


def test_dashboard_lists_tests(client):
    html = client.get("/").text
    for title in ("Reaction Time", "2-Back", "Digit Span"):
        assert title in html


def test_history_known_200_with_chart(client):
    client.post("/api/results", json={"test": "reaction-time", "score": 245.0})
    r = client.get("/history/reaction-time")
    assert r.status_code == 200
    assert "scoreChart" in r.text       # chart canvas
    assert "chart.js" in r.text         # Chart.js loaded
    assert "245.0" in r.text            # saved score is rendered
    assert "sessions" in r.text.lower()


def test_history_unknown_404(client):
    assert client.get("/history/flanker").status_code == 404


def test_history_empty_state(client):
    r = client.get("/history/n-back")
    assert r.status_code == 200
    assert "No results yet" in r.text


def test_test_page_served(client):
    r = client.get("/tests/reaction-time.html")
    assert r.status_code == 200
    assert "jspsych" in r.text.lower()


def test_unknown_static_404(client):
    assert client.get("/tests/nope.html").status_code == 404


def test_static_api_js_served(client):
    r = client.get("/static/api.js")
    assert r.status_code == 200
    assert "/api/results" in r.text
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest test_backend/test_pages.py -q`
Expected: FAIL — pages import/route errors or template load errors (templates missing).

- [ ] **Step 3: Write the routes** — full replacement of `app/pages.py`:

```python
"""HTML pages (Jinja2): dashboard and per-test history."""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates

from . import db as db_mod
from .registry import TEST_REGISTRY, is_known_test

router = APIRouter()

templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parent.parent / "templates")
)


@router.get("/")
def index(request: Request, db=Depends(db_mod.get_db)):
    recent = db_mod.get_results(db, limit=6)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"test_registry": TEST_REGISTRY, "recent": recent},
    )


@router.get("/history/{test}")
def history(test: str, request: Request, db=Depends(db_mod.get_db)):
    if not is_known_test(test):
        raise HTTPException(status_code=404, detail=f"Unknown test: {test!r}")
    info = TEST_REGISTRY[test]
    results = db_mod.get_results(db, test=test, limit=100)
    scores = [r["score"] for r in results]
    best = (min(scores) if scores else None) if info["lower_is_better"] else (max(scores) if scores else None)
    stats = {
        "count": len(results),
        "best": best,
        "latest": results[0]["score"] if results else None,
    }
    return templates.TemplateResponse(
        request=request,
        name="history.html",
        context={"test": test, "info": info, "results": results, "stats": stats},
    )
```

- [ ] **Step 4: Write the templates**

`templates/base.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{% block title %}Cognitive Battery{% endblock %}</title>
  <link rel="stylesheet" href="/static/style.css" />
</head>
<body>
  <header class="site-header">
    <a class="brand" href="/">Cognitive Battery</a>
    <nav><a href="/">Dashboard</a></nav>
  </header>
  <main class="container">
    {% block content %}{% endblock %}
  </main>
</body>
</html>
```

`templates/index.html`:

```html
{% extends "base.html" %}
{% block title %}Dashboard — Cognitive Battery{% endblock %}
{% block content %}
  <h1>Dashboard</h1>
  <section class="cards">
    {% for key, info in test_registry.items() %}
    <div class="card">
      <h2>{{ info.title }}</h2>
      <p>{{ info.blurb }}</p>
      <div class="card-actions">
        <a class="btn" href="/tests/{{ key }}.html">Start test</a>
        <a class="btn ghost" href="/history/{{ key }}">History</a>
      </div>
    </div>
    {% endfor %}
  </section>
  <section>
    <h2>Recent results</h2>
    {% if recent %}
    <table class="results-table">
      <thead><tr><th>Date</th><th>Test</th><th>Score</th></tr></thead>
      <tbody>
        {% for r in recent %}
        <tr>
          <td>{{ r.created_at }}</td>
          <td>{{ test_registry.get(r.test, {}).get("title", r.test) }}</td>
          <td>{{ r.score }} {{ test_registry.get(r.test, {}).get("unit", "") }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    {% else %}
    <p class="muted">No results saved yet — run a test to get started.</p>
    {% endif %}
  </section>
{% endblock %}
```

`templates/history.html`:

```html
{% extends "base.html" %}
{% block title %}{{ info.title }} history — Cognitive Battery{% endblock %}
{% block content %}
  <nav class="crumbs"><a href="/">Dashboard</a> / <span>{{ info.title }}</span></nav>
  <h1>{{ info.title }} history</h1>

  <section class="stats">
    <div class="stat"><div class="num">{{ stats.count }}</div><div class="lbl">sessions</div></div>
    <div class="stat"><div class="num">{{ stats.latest if stats.latest is not none else '—' }}</div><div class="lbl">latest ({{ info.unit }})</div></div>
    <div class="stat"><div class="num">{{ stats.best if stats.best is not none else '—' }}</div><div class="lbl">best ({{ info.unit }})</div></div>
  </section>

  {% if results %}
  <section>
    <h2>Score over time</h2>
    <canvas id="scoreChart" height="110"></canvas>
  </section>

  <section>
    <h2>Sessions</h2>
    <table class="results-table">
      <thead><tr><th>Date</th><th>Score</th></tr></thead>
      <tbody>
        {% for r in results %}
        <tr><td>{{ r.created_at }}</td><td>{{ r.score }} {{ info.unit }}</td></tr>
        {% endfor %}
      </tbody>
    </table>
  </section>

  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <script>
    const ordered = {{ results | tojson }}.slice().reverse(); // oldest first
    const labels = ordered.map(r => r.created_at.slice(5, 16));
    const data = ordered.map(r => r.score);
    new Chart(document.getElementById('scoreChart'), {
      type: 'line',
      data: {
        labels: labels,
        datasets: [{
          label: '{{ info.metric }} ({{ info.unit }})',
          data: data,
          borderColor: '#1a1a2e',
          backgroundColor: 'rgba(26,26,46,0.08)',
          fill: true,
          tension: 0.2
        }]
      },
      options: { scales: { y: { beginAtZero: {{ 'true' if not info.lower_is_better else 'false' }} } } }
    });
  </script>
  {% else %}
  <section>
    <p class="muted">No results yet for this test.</p>
  </section>
  {% endif %}
  <p><a class="btn ghost" href="/tests/{{ test }}.html">Take this test again</a></p>
{% endblock %}
```

`static/style.css`:

```css
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: #f7f7f7;
  color: #333;
  min-height: 100dvh;
}
.site-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 24px;
  background: #1a1a2e;
  color: #fff;
}
.site-header a { color: #fff; text-decoration: none; font-weight: 600; }
.site-header nav a { font-weight: 400; opacity: 0.85; }
.container { max-width: 820px; margin: 0 auto; padding: 32px 20px 64px; }
h1 { font-size: 28px; margin-bottom: 24px; }
h2 { font-size: 18px; margin: 28px 0 12px; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }
.card {
  background: #fff; border-radius: 12px; padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}
.card h2 { margin: 0 0 8px; font-size: 18px; }
.card p { font-size: 14px; color: #666; line-height: 1.5; margin-bottom: 16px; }
.card-actions { display: flex; gap: 10px; }
.btn {
  display: inline-block; padding: 10px 20px; border-radius: 8px;
  background: #1a1a2e; color: #fff; text-decoration: none; font-size: 14px;
  border: none; cursor: pointer;
}
.btn.ghost { background: #fff; color: #555; border: 1px solid #ccc; }
.stats { display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 8px; }
.stat {
  background: #fff; border-radius: 10px; padding: 14px 22px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05); min-width: 110px;
}
.stat .num { font-size: 26px; font-weight: 700; font-variant-numeric: tabular-nums; }
.stat .lbl { font-size: 12px; color: #888; text-transform: uppercase; letter-spacing: 0.5px; }
.results-table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
.results-table th, .results-table td { padding: 10px 14px; text-align: left; font-size: 14px; }
.results-table thead th { background: #f0f0f0; font-size: 12px; text-transform: uppercase; color: #666; }
.results-table tbody tr { border-top: 1px solid #eee; }
.muted { color: #999; font-size: 14px; }
.crumbs { font-size: 13px; color: #888; margin-bottom: 12px; }
.crumbs a { color: #555; }
```

`static/api.js`:

```js
// Shared helper: save a test result to the backend. Include via:
//   <script src="/static/api.js"></script>
async function saveResult(test, score, details) {
  try {
    const res = await fetch('/api/results', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ test: test, score: score, details: details || {} })
    });
    if (!res.ok) {
      console.error('saveResult failed:', res.status, await res.text());
      return null;
    }
    return await res.json();
  } catch (err) {
    console.error('saveResult error:', err);
    return null;
  }
}
```

- [ ] **Step 5: Remove the old static menu page**

Run: `git rm tests/index.html` (dashboard at `/` replaces it).

- [ ] **Step 6: Run tests to verify they pass**

Run: `uv run pytest test_backend -q`
Expected: all tests pass (db + api + pages).

- [ ] **Step 7: Commit**

```bash
git add app templates static test_backend
git commit -m "feat: add dashboard and per-test history pages"
```

---

### Task 4: Reaction Time — fix spec + save results

**Files:**
- Modify: `tests/reaction-time.html`
- Test: `test_backend/test_smoke.py` (add RT assertions)

**Interfaces:**
- Consumes: `static/api.js` `saveResult(test, score, details)`.
- Produces: page that satisfies the RT smoke assertions and saves `reaction-time` results (score = median RT ms; saved only when ≥1 valid test trial).

- [ ] **Step 1: Write the failing smoke tests** — create `test_backend/test_smoke.py`:

```python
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
```

- [ ] **Step 2: Run smoke tests to verify they fail**

Run: `uv run pytest test_backend/test_smoke.py -q`
Expected: FAIL — digit-span.html missing (FileNotFoundError) and RT assertions fail on `digit-span.html`/`test_common_requirements` (n-back/digit-span fail for now; RT fails on `saveResult(`/`/static/api.js`).

- [ ] **Step 3: Edit `tests/reaction-time.html`** — apply ALL of these changes:

(a) Add api.js include after the plugin scripts (line ~14, after the css link):

```html
  <link rel="stylesheet" href="https://unpkg.com/jspsych@8.2.3/css/jspsych.css" />
  <script src="/static/api.js"></script>
```

(b) Raise test trials (this is the spec fix):

```js
    const PRACTICE = 5;
    const TEST     = 20;
```

(c) Wait-phase trial — replace `on_load` and `on_finish` (document-level premature tap listener, cleaned up in on_finish):

```js
          on_load: function() {
            trialNum++;
            updateCounter();
            window._startTime = performance.now();
            window._prematureClick = false;

            var handler = function(e) {
              e.preventDefault();
              e.stopPropagation();
              window._prematureClick = true;
            };
            document.addEventListener('pointerdown', handler);
            window._prematureHandler = handler;
          },
          on_finish: function(data) {
            if (window._prematureHandler) {
              document.removeEventListener('pointerdown', window._prematureHandler);
              delete window._prematureHandler;
            }
            if (window._prematureClick) {
              data.premature_tap = true;
            }
          }
```

(d) Green-phase trial — single pointerdown listener (no double-fire), RT from `_startTime`, cleanup:

```js
          on_load: function() {
            window._startTime = performance.now();

            var circle = document.getElementById('stim-circle');
            if (circle) {
              var handler = function(e) {
                e.preventDefault();
                e.stopPropagation();
                var rt = Math.round(performance.now() - window._startTime);
                jsPsych.finishTrial({ rt: rt, phase: isPractice ? 'practice' : 'test' });
              };
              circle.addEventListener('pointerdown', handler);
              window._currentClickHandler = handler;
            }
          },
          on_finish: function() {
            if (window._currentClickHandler) {
              var circle = document.getElementById('stim-circle');
              if (circle) {
                circle.removeEventListener('pointerdown', window._currentClickHandler);
              }
              delete window._currentClickHandler;
            }
          }
```

(e) Final "Calculating results..." node — button only finishes the trial; `on_finish` renders AND saves (removes the duplicate showResults() call in the button handler):

```js
      on_load: function() {
        var btn = document.createElement('button');
        btn.textContent = 'Next';
        btn.style.cssText = 'margin-top:28px;padding:10px 36px;border:1px solid #ccc;border-radius:6px;background:#fff;color:#555;font-size:14px;cursor:pointer;';
        btn.addEventListener('click', function(e) {
          e.preventDefault();
          e.stopPropagation();
          jsPsych.finishTrial();
        });
        document.querySelector('.jspsych-content-wrapper').appendChild(btn);
      }
```

(f) `showResults()` — save once (guard flag), only when median exists, and add a Back link. Replace the function head:

```js
    function showResults() {
      var data = jsPsych.data.get().values();
      var testRTs = [];
      var premature = 0;

      for (var i = 0; i < data.length; i++) {
        if (data[i].phase === 'test' && data[i].rt != null && data[i].rt >= MIN_RT && data[i].rt <= MAX_RT) {
          testRTs.push(data[i].rt);
        }
        if (data[i].premature_tap === true) {
          premature++;
        }
      }
```

and the save block (insert after `var lv = getLevel(med);`, before building `var html`):

```js
      // Save result once (only with ≥1 valid test trial)
      if (typeof window._savedResult === 'undefined' && med != null) {
        window._savedResult = true;
        saveResult('reaction-time', Math.round(med), {
          n: testRTs.length, mean_ms: Math.round(mn),
          sd_ms: s != null ? Math.round(s) : null,
          cv: cv != null ? Math.round(cv * 10) / 10 : null,
          premature: premature,
          rts: testRTs
        });
      }
```

and add a dashboard link next to Retake in the result html string:

```js
      html += '<div class="btn" id="retake-btn">Retake</div>';
      html += ' <a class="btn" style="text-decoration:none" href="/">Back to dashboard</a>';
```

- [ ] **Step 4: Run smoke + full suite**

Run: `uv run pytest test_backend/test_smoke.py test_backend/test_pages.py -q`
Expected: RT smoke checks pass; still failing as expected: `test_common_requirements` (digit-span.html missing AND n-back.html not yet updated — lands in Task 5), `test_nback_*` (Task 5), `test_digit_span_uses_conditional_stop` (Task 6). Pages tests all pass.

- [ ] **Step 5: Commit**

```bash
git add tests/reaction-time.html
git commit -m "fix: reaction time meets spec (20 trials) and saves results"
```

---

### Task 5: N-Back — fix bugs + save results

**Files:**
- Modify: `tests/n-back.html`
- Test: `test_backend/test_smoke.py` (assertions already written in Task 4)

**Interfaces:**
- Consumes: `static/api.js`. Produces: page saving `n-back` results (score = accuracy %, details include hit/miss/FA counts).

- [ ] **Step 1: Edit `tests/n-back.html`** — apply ALL of these changes:

(a) Add api.js include after the css link:

```html
  <link rel="stylesheet" href="https://unpkg.com/jspsych@8.2.3/css/jspsych.css" />
  <script src="/static/api.js"></script>
```

(b) Match button CSS — add a `.match-btn.hidden` rule after the existing `.match-btn` rules:

```css
    .match-btn.hidden { visibility: hidden; pointer-events: none; }
```

(c) Button creation — start hidden and disabled (no layout shift; README Phase 1 TODO):

```js
    var matchBtn = document.createElement('button');
    matchBtn.className = 'match-btn hidden';
    matchBtn.textContent = 'MATCH';
    matchBtn.disabled = true;
    matchBtn.style.position = 'fixed';
    matchBtn.style.bottom = '100px';
    matchBtn.style.left = '50%';
    matchBtn.style.transform = 'translateX(-50%)';
    document.body.appendChild(matchBtn);
```

(d) Both control and test trial `on_load` — set `_startTime`, and toggle hidden/disabled instead of `display`:

```js
        on_load: function() {
          trialNum++;
          document.getElementById('cur').textContent = trialNum;
          window._startTime = performance.now();
          matchBtn.classList.toggle('hidden', i < N);
          matchBtn.disabled = i < N;

          var handler = function(e) {
            e.preventDefault();
            e.stopPropagation();
            jsPsych.finishTrial({ response: 'match', rt: Math.round(performance.now() - window._startTime) });
          };
          matchBtn.onclick = handler;
        },
```

(control phase: same but keep `rt` in the finishTrial call too — identical handler works for both; remove the old control-phase handler that lacked `rt`.)

`on_finish` in both control and test trials — delete the dead `_currentHandler` block:

```js
        on_finish: function() {
          // handler lifecycle is managed per-trial via matchBtn.onclick; nothing to clean up
        }
```

(e) `spaceHandler` — also ignore when button is hidden (class check):

```js
    var spaceHandler = function(e) {
      if (e.code !== "Space" || matchBtn.disabled) return;
      e.preventDefault();
      matchBtn.classList.add('pressed');
      matchBtn.click();
      setTimeout(function() { matchBtn.classList.remove('pressed'); }, 150);
    };
```

(no change needed — `disabled` already covers it; keep as-is.)

(f) `showResults()` — save before rendering (insert after the accuracy calculation, before `var html`):

```js
      saveResult('n-back', accuracy, {
        n_back: N,
        hits: hits, misses: misses,
        false_alarms: falseAlarms, correct_rejections: correctRejections,
        trials: total
      });
```

(g) Results html — add dashboard link next to Retake:

```js
      html += '<div class="btn" id="retake-btn">Retake</div>';
      html += ' <a class="btn" style="display:inline-block;margin-top:32px;padding:12px 36px;background:#1a1a2e;color:white;border:none;border-radius:8px;font-size:14px;text-decoration:none;cursor:pointer" href="/">Back to dashboard</a>';
```

- [ ] **Step 2: Run smoke suite**

Run: `uv run pytest test_backend/test_smoke.py -q`
Expected: fails ONLY on `test_digit_span_uses_conditional_stop` and `test_common_requirements` (digit-span.html missing), and `test_api_js_targets_backend` passes. All n-back/RT assertions pass.

- [ ] **Step 3: Run full suite (excluding expected digit-span failures)**

Run: `uv run pytest test_backend --ignore=test_backend/test_smoke.py -q`
Expected: all pass (db, api, pages). plus `uv run pytest test_backend/test_smoke.py::test_nback_sets_start_time test_backend/test_smoke.py::test_nback_has_enough_test_trials -q` passes.

- [ ] **Step 4: Commit**

```bash
git add tests/n-back.html
git commit -m "fix: n-back records response times, persistent MATCH button, saves results"
```

---

### Task 6: Digit Span — new test page

**Files:**
- Create: `tests/digit-span.html`
- Test: `test_backend/test_smoke.py` (assertions already written in Task 4)

**Interfaces:**
- Consumes: `static/api.js`; `TEST_REGISTRY["digit-span"]` already in registry (dashboard card exists, history route works).
- Produces: page satisfying digit-span smoke assertions; saves `digit-span` score = longest correct length (0 if none).

- [ ] **Step 1: Run smoke to confirm failing state (already known)**

Run: `uv run pytest test_backend/test_smoke.py::test_digit_span_uses_conditional_stop -q`
Expected: FAIL — `FileNotFoundError` (file doesn't exist yet).

- [ ] **Step 2: Write `tests/digit-span.html`** — full content:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
  <title>Digit Span</title>

  <script src="https://unpkg.com/jspsych@8.2.3"></script>
  <script src="https://unpkg.com/@jspsych/plugin-html-keyboard-response@2.1.0"></script>
  <link rel="stylesheet" href="https://unpkg.com/jspsych@8.2.3/css/jspsych.css" />
  <script src="/static/api.js"></script>

  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #f7f7f7;
      color: #333;
      min-height: 100dvh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      -webkit-tap-highlight-color: transparent;
    }

    #header {
      position: fixed;
      top: 0; left: 0; right: 0;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 14px 20px;
      font-size: 13px;
      color: #888;
      background: #fff;
      border-bottom: 1px solid #e8e8e8;
      z-index: 1000;
    }
    #header .title { font-weight: 500; color: #555; }
    #header .count { font-variant-numeric: tabular-nums; }
    #header .count strong { color: #333; font-weight: 500; }

    .jspsych-display-element {
      display: flex !important;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      width: 100% !important;
      height: 100% !important;
      padding-top: 52px;
    }
    .jspsych-content-wrapper {
      width: 100% !important;
      max-width: 480px;
      margin: 0 auto;
      display: flex !important;
      flex-direction: column;
      align-items: center;
      justify-content: center;
    }

    .digit {
      font-size: 6em;
      font-family: monospace;
      text-align: center;
      line-height: 1.2;
      margin-top: 20px;
    }

    .start-btn {
      font-size: 1.2em;
      padding: 14px 36px;
      background: #1a1a2e;
      color: white;
      border: none;
      border-radius: 12px;
      cursor: pointer;
      margin-top: 28px;
    }

    .recall { text-align: center; }
    .recall-label { font-size: 18px; color: #555; margin-bottom: 16px; }
    .buffer {
      min-height: 56px;
      font-size: 2.6em;
      font-family: monospace;
      letter-spacing: 0.3em;
      padding: 8px 16px;
      background: #fff;
      border: 2px dashed #ccc;
      border-radius: 12px;
      margin-bottom: 20px;
      color: #333;
    }
    .numpad {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
      max-width: 300px;
      margin: 0 auto 14px;
    }
    .num {
      font-size: 1.6em;
      padding: 14px 0;
      background: #fff;
      border: 1px solid #ccc;
      border-radius: 10px;
      cursor: pointer;
    }
    .num:active { background: #f0f0f0; transform: scale(0.97); }
    .numpad-actions { display: flex; gap: 10px; justify-content: center; }
    .action {
      font-size: 1.1em;
      padding: 12px 28px;
      border-radius: 10px;
      border: 1px solid #ccc;
      background: #fff;
      color: #555;
      cursor: pointer;
    }
    .action.primary { background: #1a1a2e; color: #fff; border-color: #1a1a2e; }

    .results { text-align: center; padding: 40px 20px; }
    .results h2 { font-size: 24px; font-weight: 600; margin-bottom: 24px; }
    .results .score { font-size: 72px; font-weight: 700; color: #1a1a2e; margin: 16px 0; }
    .results .label { font-size: 14px; color: #888; text-transform: uppercase; letter-spacing: 1px; }
    .results .details { font-size: 14px; color: #666; margin: 12px auto; max-width: 420px; text-align: left; line-height: 1.8; }
    .results .btn {
      display: inline-block; margin-top: 32px; padding: 12px 36px;
      background: #1a1a2e; color: white; border: none; border-radius: 8px;
      font-size: 14px; cursor: pointer; text-decoration: none;
    }
  </style>
</head>
<body>

  <div id="header">
    <div class="title">Digit Span</div>
    <div class="count"><strong id="cur">0</strong> / <span id="tot">–</span></div>
  </div>

  <script>
    // ── Task parameters ────────────────────────────────
    const START_LENGTH = 2;
    const MAX_LENGTH = 9;
    const DIGIT_MS = 1000;                 // 1 digit per second (spec)
    const TRIALS_PER_LENGTH = 2;

    // ── Sequence generation ────────────────────────────
    // Digits 1-9, no immediate repeats (avoids the "2 2" confound).
    function genSeq(len) {
      const s = [];
      while (s.length < len) {
        const d = String(Math.floor(Math.random() * 9) + 1);
        if (s[s.length - 1] !== d) s.push(d);
      }
      return s.join('');
    }

    // Two sequences per length, for lengths START_LENGTH..MAX_LENGTH.
    // Pre-generated once so a session is fully determined up front.
    const SEQUENCES = [];
    const LENGTHS = [];
    for (let len = START_LENGTH; len <= MAX_LENGTH; len++) {
      for (let t = 0; t < TRIALS_PER_LENGTH; t++) {
        SEQUENCES.push(genSeq(len));
        LENGTHS.push(len);
      }
    }
    const TOTAL_BLOCKS = SEQUENCES.length;

    // ── Session state ──────────────────────────────────
    const session = { stopped: false, span: 0, attempts: [] };

    const jsPsych = initJsPsych({
      default_iti: 0,
      on_finish: function() { showResults(); }
    });

    const timeline = [];

    // ── Instructions ───────────────────────────────────
    timeline.push({
      type: jsPsychHtmlKeyboardResponse,
      stimulus: `
        <div style="font-family:sans-serif;text-align:center;font-size:1em;max-width:360px;margin:0 auto">
          <strong style="font-size:1.1em">Digit Span</strong><br><br>
          You will see sequences of digits, one at a time.<br><br>
          After each sequence, enter the digits <strong>in the same order</strong>
          using the number pad or keyboard, then press <strong>Submit</strong>.<br><br>
          You'll start with short sequences and progress to longer ones.
          <button class="start-btn" id="start-btn">Start</button>
        </div>`,
      choices: 'NO_KEYS',
      trial_duration: null,
      on_load: function() {
        var btn = document.getElementById('start-btn');
        if (btn) {
          btn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            jsPsych.finishTrial();
          });
        }
      }
    });

    // ── Recall trial factory ───────────────────────────
    function recallTrial(seq, length) {
      return {
        type: jsPsychHtmlKeyboardResponse,
        stimulus: `
          <div class="recall">
            <div class="recall-label">Enter the digits you saw, in order</div>
            <div class="buffer" id="recall-buffer"></div>
            <div class="numpad" id="numpad">
              <button class="num" data-d="1">1</button><button class="num" data-d="2">2</button><button class="num" data-d="3">3</button>
              <button class="num" data-d="4">4</button><button class="num" data-d="5">5</button><button class="num" data-d="6">6</button>
              <button class="num" data-d="7">7</button><button class="num" data-d="8">8</button><button class="num" data-d="9">9</button>
            </div>
            <div class="numpad-actions">
              <button class="action" id="clear-btn">Clear</button>
              <button class="action primary" id="submit-btn">Submit</button>
            </div>
          </div>`,
        choices: 'NO_KEYS',
        trial_duration: null,
        data: { phase: 'recall', length: length, seq: seq },
        on_load: function() {
          let buffer = '';
          var bufEl = document.getElementById('recall-buffer');
          var numpad = document.getElementById('numpad');
          var clearBtn = document.getElementById('clear-btn');
          var submitBtn = document.getElementById('submit-btn');

          function refresh() { bufEl.textContent = buffer || '\u00A0'; }
          refresh();

          function appendKey(d) {
            if (buffer.length < length) { buffer += d; refresh(); }
          }
          function submit() {
            if (!buffer) return;
            jsPsych.finishTrial({ response: buffer, correct: buffer === seq });
          }
          var keyHandler = function(e) {
            if (e.key >= '1' && e.key <= '9') { e.preventDefault(); appendKey(e.key); }
            else if (e.key === 'Backspace') { e.preventDefault(); buffer = buffer.slice(0, -1); refresh(); }
            else if (e.key === 'Enter') { e.preventDefault(); submit(); }
          };

          document.addEventListener('keydown', keyHandler);
          document.addEventListener('keydown', keyHandler);
          window._keyHandler = keyHandler;   // removed in on_finish — must NOT leak across trials

          var numHandler = function(e) {
            if (!e.target.dataset || !e.target.dataset.d) return;
            e.preventDefault();
            appendKey(e.target.dataset.d);
          };
          numpad.addEventListener('pointerdown', numHandler);
          clearBtn.addEventListener('pointerdown', function(e) { e.preventDefault(); buffer = ''; refresh(); });
          submitBtn.addEventListener('pointerdown', function(e) { e.preventDefault(); submit(); });
        },
        on_finish: function(data) {
          document.removeEventListener('keydown', window._keyHandler);
          delete window._keyHandler;

          session.attempts.push({
            length: length, digits: seq,
            response: data.response, correct: data.correct
          });
          document.getElementById('cur').textContent = session.attempts.length;

          if (data.correct) {
            session.span = Math.max(session.span, length);
          } else {
            var fails = session.attempts.filter(function(a) { return a.length === length && !a.correct; }).length;
            if (fails >= TRIALS_PER_LENGTH) {
              session.stopped = true;   // stop rule: both trials at this length failed
            }
          }
        }
      };
    }

    // ── Trial blocks (one per recall attempt) ─────────
    // Each block: digit presentation (1 s each) + recall.
    // conditional_function = dynamic stop rule (spec): skipped once
    // both trials at a length have failed.
    const blocks = [];
    for (let i = 0; i < TOTAL_BLOCKS; i++) {
      (function(idx) {
        const seq = SEQUENCES[idx];
        const length = LENGTHS[idx];
        const presentTrials = [];
        for (let d = 0; d < seq.length; d++) {
          presentTrials.push({
            type: jsPsychHtmlKeyboardResponse,
            stimulus: '<div class="digit">' + seq[d] + '</div>',
            choices: 'NO_KEYS',
            stimulus_duration: DIGIT_MS,
            trial_duration: DIGIT_MS,
            data: { phase: 'present', length: length, position: d }
          });
        }
        blocks.push({
          timeline: presentTrials.concat([recallTrial(seq, length)]),
          conditional_function: function() { return !session.stopped; }
        });
      })(i);
    }

    timeline.push({ timeline: blocks });

    // ── Done ───────────────────────────────────────────
    timeline.push({
      type: jsPsychHtmlKeyboardResponse,
      stimulus: '<div class="recall-label">Calculating results…</div>',
      choices: 'NO_KEYS',
      trial_duration: 900
    });

    jsPsych.run(timeline);

    // ── Results ────────────────────────────────────────
    function showResults() {
      document.getElementById('header').style.display = 'none';

      var span = session.span;
      saveResult('digit-span', span, { attempts: session.attempts });

      var html = '<div class="results">';
      html += '<h2>Your Results</h2>';
      html += '<div class="score">' + (span > 0 ? span : '—') + '</div>';
      html += '<div class="label">longest span (digits)</div>';
      html += '<div class="details">';
      session.attempts.forEach(function(a) {
        html += (a.correct ? '✓' : '✗') + ' ' + a.length + ' digits: saw ' + a.digits +
                ' · you entered ' + (a.response || '—') + '<br>';
      });
      html += '</div>';
      html += '<div><a class="btn" id="retake-btn" href="javascript:location.reload()">Retake</a>';
      html += ' <a class="btn" href="/">Back to dashboard</a></div>';
      html += '</div>';

      document.body.innerHTML = html;
    }
  </script>
</body>
</html>
```

- [ ] **Step 3: Run smoke tests**

Run: `uv run pytest test_backend/test_smoke.py -q`
Expected: all smoke tests pass (common + RT + n-back + digit-span + api.js).

- [ ] **Step 4: Run the full suite**

Run: `uv run pytest -q`
Expected: all pass (db, api, pages, smoke).

- [ ] **Step 5: Commit**

```bash
git add tests/digit-span.html
git commit -m "feat: add digit span test with adaptive length and result saving"
```

---

### Task 7: Docs, final verification

**Files:**
- Modify: `README.md`
- Test: full suite + live server smoke (curl)

**Interfaces:**
- Consumes: everything built in Tasks 1–6.

- [ ] **Step 1: Update `README.md`** — rewrite the "Implemented" table to:

```
| **Reaction Time** | Sensorimotor processing speed | Median RT (ms) — lower better | [→](docs/tests/reaction-time.md) |
| **2-Back** | Working memory updating | Accuracy % — higher better | [→](docs/tests/n-back.md) |
| **Digit Span** | Verbal short-term memory capacity | Longest span correct — higher better | [→](docs/tests/digit-span.md) |
```

(remove the Digit Span and Stroop rows from "Implemented" — Stroop is still planned; move Digit Span out of "Planned"), update the "Running" section to:

```bash
uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 9977 --reload
```

remove the Docker line, and replace the TODO section's completed items: check off Phase 1 RT/N-Back fixes, add "Phase 1b (MVP) — results storage: ✝ done" notes at the top of Phase 2's restructure:
```
### Phase 2 — Restructure
- [x] MVP backend shipped with this phase (app/ package, FastAPI + SQLite, dashboard, history) — auth and
      full Jinja2 conversion of test pages still TODO
```
and check the results-persistence bullet in Phase 3's prerequisites if present. Keep edits factual and small.

- [ ] **Step 2: Run the full test suite (fresh)**

Run: `uv run pytest -q`
Expected: ALL pass, 0 failures. Record the exact count.

- [ ] **Step 3: Live server smoke test**

Run:
```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 9977 >/tmp/cogbatt.log 2>&1 &
sleep 2
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:9977/            # expect 200
curl -s http://127.0.0.1:9977/api/results | head -c 200                    # expect {"results":[]}
curl -s -X POST http://127.0.0.1:9977/api/results -H 'Content-Type: application/json' \
  -d '{"test":"reaction-time","score":245.5,"details":{"n":20}}'           # expect {"id":1,...}
curl -s "http://127.0.0.1:9977/api/results?test=reaction-time" | head -c 300
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:9977/history/reaction-time   # expect 200
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:9977/tests/digit-span.html    # expect 200
kill %1
```
Expected: 200 / `{"results":[]}` / `{"id":1,...}` / results list / 200 / 200. Then remove the smoke-test DB row by resetting the data dir (`rm -rf data` — dev artifact only, gitignored).

- [ ] **Step 4: Manual browser verification (documented, not automated)** — for each of `/tests/reaction-time.html`, `/tests/n-back.html`, `/tests/digit-span.html` with the server running: complete the test, confirm the results screen shows a saved score, and confirm the score appears on `/` (Recent results) and `/history/<test>` chart. Note anything unexpected here in the final report.

- [ ] **Step 5: Commit**

```bash
git add README.md
git commit -m "docs: update README to match MVP reality"
```

---

## Execution Handoff

Plan complete. **Execution choice: inline execution in this session** (per superpowers:executing-plans), because the tasks are tightly coupled — they build one application facing shared interfaces, and the plan carries complete code for every step. Per the subagent-driven-development decision tree, tightly coupled single-app work executes inline; subagents get used where they genuinely add value: a fresh-context review of the finished branch at the end (capable model), and targeted parallel help only if a task stalls.

Final verification gate (Task 7 Step 2, re-run before merge): `uv run pytest -q` — all pass. Then superpowers:finishing-a-development-branch (merge `mvp-results` → `main`).
