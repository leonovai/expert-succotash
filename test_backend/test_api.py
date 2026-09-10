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
    # httpx refuses to serialize NaN, so send a raw body with a literal NaN
    # (valid input for Python's json.loads — a hostile client could send this).
    r = client.post(
        "/api/results",
        content='{"test": "n-back", "score": NaN}',
        headers={"Content-Type": "application/json"},
    )
    assert r.status_code == 422


def test_post_infinite_score_422(client):
    # Infinity IS valid in Python's json module — this exercises math.isfinite
    # in app/api.py directly (NaN never reaches it: json.loads rejects it).
    r = client.post(
        "/api/results",
        content='{"test": "n-back", "score": Infinity}',
        headers={"Content-Type": "application/json"},
    )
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
