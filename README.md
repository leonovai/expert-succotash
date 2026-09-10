# Cognitive Battery

A cognitive performance tracker for personal use and small groups. Run standardised tests in the browser, store results per user, and watch scores change over time.

**Stack:** FastAPI + SQLite · Jinja2 templates · jsPsych (test logic) · Chart.js · Alpine.js (planned)  
**Runs on:** Raspberry Pi, no cloud required.

For the full architecture plan, DB schema, and phased development roadmap see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Running (current, development)

```bash
uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 9977 --reload
```

Open http://localhost:9977 — dashboard lists the tests, history pages chart saved results.

Tests: `uv run pytest`

---

## Tests

Detailed documentation for each test (construct, procedure, scoring, normative values, confounds, references) is in [`docs/tests/`](docs/tests/).

### Implemented

| Test | Measures | Score | Detail |
|---|---|---|---|
| **Reaction Time** | Sensorimotor processing speed | Median RT (ms) — lower better | [→](docs/tests/reaction-time.md) |
| **Digit Span** | Verbal short-term memory capacity | Longest span correct — higher better | [→](docs/tests/digit-span.md) |
| **2-Back** | Working memory updating | Accuracy % — higher better | [→](docs/tests/n-back.md) |

### Planned

| Test | Measures | Detail |
|---|---|---|
| **Stroop** | Inhibitory control | [→](docs/tests/stroop.md) |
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

## TODO

### MVP (done) — results now persist
- [x] FastAPI + SQLite backend (`app/` package), results saved from every test
- [x] Dashboard with test cards + recent results; per-test history with Chart.js line chart
- [x] Reaction time: 20 scorable trials (≥20 needed for reliable scores), premature taps tracked
- [x] N-Back: persistent MATCH button (no layout shift), response times recorded
- [x] Digit Span test implemented (visual presentation, adaptive length 2–9)

### Phase 1 — Fix existing tests
- [x] Reaction time: trial counter persistent during both grey and green phases
- [x] N-back: MATCH button always occupies same space (no layout shift), button press feedback
- [ ] Stroop: blank ITI instead of fixation cross

### Phase 2 — Restructure
- [x] `app/` package (main, db, api, pages routes) — done as part of MVP
- [ ] Move test HTML pages into `templates/` with Jinja2 (currently static in `tests/`)
- [x] Shared `static/style.css`

### Phase 3 — Auth
- [ ] `users`/`sessions` tables — schema exists, seeded `local` user; register/login/logout routes TODO
- [ ] Session cookie (signed, httponly, 30-day sliding expiry)
- [ ] Scope results to logged-in user (currently all writes use the local user)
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
