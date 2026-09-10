# Cognitive Battery — Vertical MVP Design

**Date:** 2026-09-10
**Status:** Approved (user: "Just follow the recommended plan, use your own judgement, finish the development")

## Goal

Make the core loop work end-to-end: **run a test → score saved → see your history charted**. This is the
"vertical MVP" slice of the repo's 5-phase roadmap (docs/ARCHITECTURE.md): fix the 2 existing tests,
add Digit Span, build a minimal FastAPI + SQLite backend (no auth), save results from tests, and show a
per-test history with a Chart.js line chart.

Out of scope for this plan (documented in roadmap): auth (Phase 3), remaining tests (Phase 4), CSV export
and normative bands (Phase 5), Docker, vendoring jsPsych offline, Phase 2 full template restructure of
test pages.

## Non-Negotiable Constraints

- Python >= 3.14 (pinned in `.python-version`), managed with `uv`. **No Docker**, no compose, no Dockerfile.
- Dev setup and boot only via `uv`: `uv run pytest` for tests, `uv run uvicorn app.main:app --host 0.0.0.0 --port 9977` to run.
- Runtime dependencies limited to: `fastapi`, `uvicorn`, `jinja2`. Dev: `pytest`, `httpx` (for FastAPI TestClient).
- Every existing/new test page must end with a `saveResult(test, score, details)` call to the backend.
- Schema must match `docs/ARCHITECTURE.md` so Phase 3 (auth) adds zero migrations.

## Design Decisions (Rulings)

| # | Decision | Why | Cost if wrong |
|---|---|---|---|
| R1 | stdlib `sqlite3` (sync) for DB, not `aiosqlite` | Nothing exists yet; one less dependency; trivially testable with pytest; FastAPI runs sync `def` endpoints in a threadpool so blocking DB calls are fine at this scale | Higher latency under concurrent writes — irrelevant for <20 users |
| R2 | `users`/`sessions` tables exist now, seeded with a single `local` user (id=1); **no auth logic this plan** | Architecture's schema is already designed; building it now means Phase 3 is purely additive; all MVP writes go to user 1 | Unused schema rows if multi-user never happens |
| R3 | Test pages remain static HTML in `tests/`, served at `/tests/{name}`; shared `/static/api.js` `saveResult()` helper | The architecture doc itself prescribes `static/api.js — saveResult() helper`; converting test pages to Jinja2 is Phase 2 work | Slight template inconsistency until Phase 2 |
| R4 | RT test trials raised 5 → 20 | Spec docs: "Test trials: 20–100. Anything under 20 has poor reliability" | Test takes ~45 s longer |
| R5 | Digit Span uses **visual** presentation (1 s/digit), numpad+keyboard recall buffer, digits 1–9 no immediate repeats, start length 2, max 9, two trials per length, stop when both trials at a length fail, score = longest correctly recalled length (0 if none) | Matches digit-span.md procedure; docs explicitly allow visual presentation ("Visual presentation is a separate variant"); no audio assets needed; dynamic stop via jsPsych 8 `conditional_function` (verified in _ref_docs) | Purists prefer auditory; documented variant |
| R6 | Python tests live in `test_backend/` (pytest `testpaths`), HTML pages keep `tests/` | Name collision avoided; zero churn to existing page paths | Unusual test dir name |
| R7 | Work on feature branch `mvp-results`, merge to main at the end | superpowers rules: never build on main without explicit consent; repo convention is direct-to-main, but a branch is cheap insurance for a multi-commit feature | One merge step |
| R8 | No CSV export, no auth pages, jsPsych 8.2.3 stays on unpkg CDN | MVP scope; offline vendoring deferred (flagged gap) | Pi without internet cannot load test pages yet |
| R9 | Delete `main.py` stub; entry point becomes `app.main:app` | README already documents `uvicorn app:app`; the stub is dead code | — |
| R10 | Bug fixes in existing pages: N-Back `_startTime` never set (RT NaN), dead `window._currentHandler` cleanup, RT double-fire from `pointerdown`+`click` both listening | Found by reading the code during planning | — |

## Architecture

```
Cognitive Battery (FastAPI, one process, port 9977)
│
├── app/
│   ├── __init__.py
│   ├── main.py      # create_app() factory, lifespan (DB init), static mounts, router include
│   ├── db.py        # sqlite3 connect/init + save_result/get_results + get_db dependency
│   ├── registry.py  # TEST_REGISTRY (single source of truth for test names/metadata)
│   ├── api.py       # POST/GET /api/results
│   └── pages.py     # GET / (dashboard), GET /history/{test}
│
├── templates/       # base.html, index.html (dashboard), history.html
├── static/          # style.css (shared), api.js (saveResult helper)
├── tests/           # static test pages: reaction-time.html, n-back.html, digit-span.html (served /tests/{name})
├── data/results.db  # SQLite (gitignored, created at startup, or via env/param override)
└── test_backend/    # pytest suite
```

### Database schema (exactly per ARCHITECTURE.md, forward-compatible)

```sql
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    email         TEXT UNIQUE,
    password_hash TEXT NOT NULL DEFAULT '',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS sessions (
    id         TEXT PRIMARY KEY,            -- UUID (future auth)
    user_id    INTEGER NOT NULL REFERENCES users(id),
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS results (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    test       TEXT NOT NULL,
    score      REAL NOT NULL,
    details    TEXT NOT NULL DEFAULT '{}',  -- JSON object
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_results_user_test ON results(user_id, test);
CREATE INDEX IF NOT EXISTS idx_sessions_user     ON sessions(user_id);
```

Seed at init: `INSERT OR IGNORE INTO users (id, username, password_hash) VALUES (1, 'local', '');`
All MVP writes use `user_id = LOCAL_USER_ID = 1`.

### API

- `POST /api/results` — body `{"test": str, "score": float, "details": {}}` (details optional).
  - 201 + `{"id", "created_at"}` on success.
  - 422 if `test` not in TEST_REGISTRY, score not finite, malformed body.
- `GET /api/results?test=<name>` — `{"results": [{id, test, score, details, created_at}...]}`,
  newest first, limit 100. `test` optional (all tests).

### Pages

- `GET /` — Jinja2 dashboard: nav, one card per test in TEST_REGISTRY (Start + History links),
  "Recent results" list (last 6 across all tests).
- `GET /tests/<file>` — static HTML via StaticFiles mount (404 for unknown files).
- `GET /history/<test>` — Jinja2 page: stat chips (count / best / latest), Chart.js line chart
  (Chart.js 4 via jsDelivr CDN), recent results table. 404 for unknown test.

### Test pages

All pages include `jsPsych@8.2.3` + needed plugins from unpkg (unchanged), and `<script src="/static/api.js">`.
On completion each page computes its primary score and calls `window.saveResult(test, score, details)`,
then renders results with a "Back to dashboard" link.

- **Reaction Time:** PRACTICE=5, TEST=20 (R4). Median RT (ms), mean/SD/CV, premature taps tracked but
  excluded. Fixes: pointerdown-only listener (no double fire), document-level premature-tap listener during
  wait phase (cleanup in on_finish).
- **N-Back:** existing structure kept (control 5 + test 30, accuracy %). Fixes: set `window._startTime` in
  on_load (currently unset → NaN RTs), remove dead `_currentHandler` noise, MATCH button uses
  visibility-hide/disable for first N trials (no layout shift) — per README Phase 1 TODO.
- **Digit Span (new):** visual digit presentation 1/s; recall via on-screen numpad + keyboard (0-9 digits,
  Backspace, Enter); two trials per length 2..9; stop when both trials at a length fail (jsPsych 8
  `conditional_function` per trial-block, computed at run time); score = longest correct length (0 if none);
  details include attempt list `{length, digits, response, correct}`.

### Testing strategy

- Unit: `test_backend/test_db.py` — schema init idempotence, seed user, save/get roundtrip, filter,
  newest-first order, details JSON roundtrip (fresh tmp DB per test).
- API: `test_backend/test_api.py` — TestClient against `create_app(tmp_db)`: valid POST→201 & row persisted,
  unknown test→422, non-finite score→422, GET filter/newest-first, GET empty.
- Pages: `test_backend/test_pages.py` — / 200 + titles, /history known 200 + chart data present, unknown 404,
  /tests/reaction-time.html 200, unknown static 404, /static/api.js 200.
- Static smoke: `test_backend/test_smoke.py` — regex checks per test page (each must include
  `initJsPsych(`, absolute `/static/api.js`, `saveResult(`; RT: TEST>=20 + rt calc; N-Back: TEST_TRIALS>=20
  + `_startTime = performance.now()`; Digit Span: `conditional_function`, MAX_LENGTH 9).
- jsPsych runtime behavior is verified manually once at the end (browser pass + curl checks), since
  jsPsych timing makes scripted E2E slow/flaky — documented verification step, not automated.

### Deployment note (unchanged this plan)

Router boots `uv run uvicorn app.main:app --host 0.0.0.0 --port 9977`. DB at `data/results.db`,
`COGNITIVE_BATTERY_DB` env var can override. README updated to match reality.

## Files

Create: `app/{__init__,main,db,registry,api,pages}.py`, `templates/{base,index,history}.html`,
`static/{style.css,api.js}`, `tests/digit-span.html`, `test_backend/{conftest,test_db,test_api,test_pages,test_smoke}.py`,
`docs/superpowers/specs/2026-09-10-cognitive-battery-mvp-design.md` (this file),
`docs/superpowers/plans/2026-09-10-cognitive-battery-mvp.md` (implementation plan).

Modify: `pyproject.toml` (deps + pytest config), `.gitignore` (data/, __pycache__/, .pytest_cache/, .superpowers/),
`tests/reaction-time.html`, `tests/n-back.html`, `README.md`, `uv.lock` (regenerated).
Delete: `main.py` (stub), `tests/index.html` (replaced by dashboard).
