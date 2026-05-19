# Cognitive Battery

A cognitive performance tracker for personal use and small groups. Run standardised tests in the browser, store results per user, and watch scores change over time.

**Stack:** FastAPI + SQLite · Jinja2 templates · jsPsych (test logic) · Chart.js · Alpine.js (planned)  
**Runs on:** Raspberry Pi, no cloud required.

For the full architecture plan, DB schema, and phased development roadmap see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Running (current, development)

```bash
uv run uvicorn app:app --host 0.0.0.0 --port 9977 --reload
```

Or with Docker:

```bash
docker compose up
```

---

## Tests

Detailed documentation for each test (construct, procedure, scoring, normative values, confounds, references) is in [`docs/tests/`](docs/tests/).

### Implemented

| Test | Measures | Score | Detail |
|---|---|---|---|
| **Reaction Time** | Sensorimotor processing speed | Mean RT (ms) — lower better | [→](docs/tests/reaction-time.md) |
| **Digit Span** | Verbal short-term memory capacity | Longest span correct — higher better | [→](docs/tests/digit-span.md) |
| **2-Back** | Working memory updating | Accuracy % — higher better | [→](docs/tests/n-back.md) |
| **Stroop** | Inhibitory control | Interference (ms) — lower better | [→](docs/tests/stroop.md) |

### Planned

| Test | Measures | Detail |
|---|---|---|
| **Go/No-Go** | Response inhibition / impulse control | [→](docs/tests/go-nogo.md) |
| **Flanker** | Attentional conflict resolution | [→](docs/tests/flanker.md) |
| **Task Switching** | Cognitive flexibility | [→](docs/tests/task-switching.md) |
| **Spatial Span (Corsi)** | Visuospatial short-term memory | [→](docs/tests/spatial-span.md) |

---

## TODO

### Phase 1 — Fix existing tests
- [ ] Reaction time: trial counter persistent during both grey and green phases
- [ ] N-back: MATCH button always occupies same space (no layout shift), button press feedback
- [ ] Digit span: Enter key reliable across devices
- [ ] Stroop: blank ITI instead of fixation cross

### Phase 2 — Restructure
- [ ] Split `app.py` into `app/` package (main, auth, db, routes)
- [ ] Move HTML to `templates/` with Jinja2 (shared base layout, nav, auth state)
- [ ] Shared `static/style.css`

### Phase 3 — Auth
- [ ] `users` table (id, username, password\_hash, created\_at)
- [ ] `sessions` table (id, user\_id, expires\_at)
- [ ] `user_id` FK on `results`
- [ ] Register / login / logout routes
- [ ] Session cookie (signed, httponly, 30-day sliding expiry)
- [ ] All result queries scoped to logged-in user
- [ ] Rate-limit login attempts

### Phase 4 — New tests
- [ ] Go/No-Go
- [ ] Flanker
- [ ] Task Switching
- [ ] Spatial Span (Corsi Blocks)

### Phase 5 — Analytics
- [ ] Per-test history page
- [ ] Normative reference bands on charts
- [ ] CSV export (`GET /api/results/export`)

### Other
- [ ] systemd service file for Pi deployment
- [ ] Tailscale for remote access (friends)
- [ ] Dark mode
