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
