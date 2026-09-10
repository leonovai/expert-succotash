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
