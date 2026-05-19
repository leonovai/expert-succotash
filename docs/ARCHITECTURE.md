# Architecture & Development Plan

## Goals

- Multi-user: friends can register, log in, and see their own data.
- Self-hosted on a Raspberry Pi (low memory, no Docker overhead required).
- Python backend (you know it; easier to maintain).
- Frontend: minimal JS, no heavy framework if possible — plain HTML + a thin layer of interactivity.
- Tests run correctly and score reliably. No visual glitches.
- Simple enough to understand the full stack without prior web experience.

---

## Recommended Stack

### Backend: FastAPI + SQLite → PostgreSQL (later)

Keep FastAPI — it is the right choice. It is fast enough for a Pi, has excellent docs, type-safe, and you already have it running.

SQLite is fine for personal use and small friend groups (< 20 users, < 100 sessions/day). Upgrade to PostgreSQL only if you need concurrent writes from many users simultaneously.

Add:
- `python-jose` or `PyJWT` — JWT token signing.
- `passlib[bcrypt]` — password hashing.
- `itsdangerous` (or `python-multipart`) — form parsing.

No ORM needed for this scale — raw SQL via `aiosqlite` is transparent and fast. If you want an ORM later, use `SQLModel` (built by the FastAPI author, integrates cleanly).

### Frontend: Jinja2 templates + Alpine.js

- **Jinja2**: server-side HTML rendering. FastAPI has built-in support. Pages are served as complete HTML — no separate API calls for the initial load.
- **Alpine.js** (15 KB, no build step): small declarative JS for UI interactivity (showing/hiding panels, toggling state). Add it with a single `<script>` tag. No npm, no bundler, no node_modules.
- **jsPsych**: keep for test logic. It handles timing, trial structure, and data collection correctly. Reimplementing this from scratch would take weeks and introduce bugs.
- **Chart.js**: keep for results charts.
- No React, Vue, or Svelte. They require a build step, node_modules, and frontend tooling that adds operational complexity on a Pi.

### Auth: Session cookies (not JWT)

For a Pi-hosted app for friends, session cookies are simpler and more appropriate than JWT:
- Server keeps a sessions table in the DB (session_id, user_id, expires_at).
- Login sets a signed httponly cookie.
- No token refresh logic. Sessions expire after N days.
- `itsdangerous.URLSafeTimedSerializer` for signing cookies.

JWT is fine too but adds statefulness complexity (token revocation) that isn't worth it here.

---

## Database Schema

```sql
CREATE TABLE users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    username    TEXT NOT NULL UNIQUE,
    email       TEXT UNIQUE,
    password_hash TEXT NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sessions (
    id          TEXT PRIMARY KEY,       -- UUID
    user_id     INTEGER NOT NULL REFERENCES users(id),
    expires_at  DATETIME NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE results (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    test        TEXT NOT NULL,
    score       REAL NOT NULL,
    metadata    TEXT,                   -- JSON blob
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_results_user_test ON results(user_id, test);
CREATE INDEX idx_sessions_user     ON sessions(user_id);
```

---

## Project Structure

```
cognitive-battery/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, lifespan, mounts
│   ├── auth.py              # login, register, session logic
│   ├── db.py                # aiosqlite connection pool, migrations
│   ├── models.py            # Pydantic models (request/response schemas)
│   └── routes/
│       ├── api.py           # /api/results (GET, POST)
│       └── pages.py         # HTML page routes (Jinja2 responses)
├── templates/
│   ├── base.html            # shared layout: nav, header, footer
│   ├── index.html           # dashboard
│   ├── login.html
│   ├── register.html
│   └── tests/               # one template per test
│       ├── reaction-time.html
│       ├── digit-span.html
│       ├── n-back.html
│       ├── stroop.html
│       └── ...
├── static/
│   ├── api.js               # saveResult() helper (unchanged)
│   └── style.css            # shared styles
├── docs/
│   ├── ARCHITECTURE.md      # this file
│   └── tests/               # per-test documentation
├── data/
│   └── results.db
├── pyproject.toml
└── README.md
```

---

## Development Plan

### Phase 1 — Clean up existing tests (do this first)

Each test has visual bugs (layout shifts, missing counters, broken Enter). Fix these properly before adding auth — debugging is easier without the auth layer.

**Reaction time:**
- Trial counter must be a persistent `<div>` outside jsPsych's render area (position:fixed or in a dedicated DOM node above the jspsych container). Update it with `document.getElementById()` in `on_load`. Never put it inside the stimulus string.
- Green circle phase: counter must remain visible. Only update the counter in on_load of each grey phase — since the div is persistent, it stays during green.
- Premature clicks: correct approach is a `pointerdown` listener on `document` during the wait phase, removed immediately in `on_finish`.

**N-back:**
- MATCH button must always be in the DOM, same position, same size. For first N trials: `visibility:hidden` + `pointer-events:none` + `disabled`. This reserves layout space without making it interactive.
- Counter: same approach as reaction time — persistent fixed div, update in `on_load`.
- Button press feedback: CSS `:active` pseudo-class handles this for clicks. For spacebar: add `.pressed` class on keydown, remove 150 ms later.

**Digit span:**
- Enter key: use `document.querySelector("button.submit-btn")` — do NOT use jsPsych's internal class names, they are implementation details that can change.

**Stroop:**
- Fixation cross confuses users. Replace with blank ITI (200–300 ms).
- Layout: button gap between color buttons should be consistent.

### Phase 2 — Restructure project layout

Move from single-file `app.py` to the `app/` package structure above. No new features — just reorganise so the codebase is maintainable.

Move HTML files from `static/` to `templates/` and serve them via Jinja2 (`TemplateResponse`). This enables template inheritance (shared nav, header, auth state) and server-side variable injection (username, scores).

Add `static/style.css` with shared styles (card, button, layout) so each test page isn't repeating CSS.

### Phase 3 — Auth

Implement in this order:

1. `db.py`: add `users` and `sessions` tables to init migration.
2. `auth.py`: `register(username, password)`, `login(username, password) → session_id`, `get_current_user(request) → user | None`, `logout(session_id)`.
3. `routes/pages.py`: login and register page routes. On success, set cookie and redirect to dashboard.
4. Middleware or dependency: `get_current_user` as a FastAPI dependency. Protected routes return 401 or redirect to `/login` if no valid session.
5. Scope all results queries to `user_id`. Dashboard only shows the logged-in user's data.
6. Templates: show username in nav, logout button.

**Password requirements**: minimum 8 characters, bcrypt hashed (cost factor 12). No email verification needed for friends-only deployment.

**Session expiry**: 30 days, sliding (updated on each request). Store expiry in `sessions` table — delete expired sessions on login.

### Phase 4 — Per-test improvements

Once auth and structure are stable:

- Add backward digit span.
- Add Go/No-Go (see `docs/tests/go-nogo.md`).
- Add Flanker (see `docs/tests/flanker.md`).
- Add Task Switching (see `docs/tests/task-switching.md`).
- Add Spatial Span / Corsi (see `docs/tests/spatial-span.md`).

Each test: branch → build → test manually → fix → merge. One at a time.

### Phase 5 — Results & analytics

- Per-test history page: full list of sessions with date, score, key metadata.
- Trend chart per test: all sessions over time.
- Basic normative comparison: show where your score falls relative to published population norms (stored as constants, not computed — just a static reference band on the chart).
- CSV export: `GET /api/results/export?test=stroop` → returns CSV of all user's results.

---

## What NOT to do

- **No React/Vue/Svelte**: build step, npm, node_modules are not worth it for this scale. Alpine.js is enough.
- **No Docker** (unless you want it): on a Pi, it adds overhead. Run directly with `uvicorn` managed by `systemd`.
- **No Redis**: SQLite sessions are fine.
- **No Celery/background tasks**: nothing here needs async jobs.
- **No email verification**: adds complexity (SMTP config, link expiry) that's unnecessary for a private friend group.
- **No jsPsych replacement**: it handles timing correctly and is battle-tested. Rewriting test logic from scratch would introduce subtle timing bugs that are hard to detect.

---

## Deployment on Raspberry Pi

```ini
# /etc/systemd/system/cognitive-battery.service
[Unit]
Description=Cognitive Battery
After=network.target

[Service]
User=artem
WorkingDirectory=/home/artem/code/cognitive-battery
ExecStart=/home/artem/code/cognitive-battery/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 9977
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable cognitive-battery
sudo systemctl start cognitive-battery
```

Access via local IP on your network. If you want it internet-accessible: use Tailscale (zero config, secure VPN for friends) rather than exposing the port directly.

---

## Security notes (minimum viable)

- Passwords: bcrypt, never stored in plaintext.
- Sessions: signed cookie with `itsdangerous`, httponly, SameSite=Lax.
- No HTTPS needed on a private LAN; add if internet-exposed (Let's Encrypt via nginx reverse proxy).
- Results: always filtered by `user_id` — one user cannot access another's data.
- No admin panel needed unless you want it.
- Rate-limit login attempts: simple in-memory counter (or `slowapi`) to prevent brute force.
