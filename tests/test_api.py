from fastapi.testclient import TestClient

from aidungeon.app import app, set_store
from aidungeon.world import WorldStore


def test_new_game_and_action():
    set_store(WorldStore())
    client = TestClient(app)
    r = client.post("/sessions", json={"player_name": "Luna"})
    assert r.status_code == 200
    data = r.json()
    sid = data["session_id"]
    assert "narration" in data

    r2 = client.post(f"/sessions/{sid}/action", json={"input": "look"})
    assert r2.status_code == 200
    assert "tavern" in r2.json()["narration"].lower()

    r3 = client.get(f"/sessions/{sid}")
    assert len(r3.json()["history"]) >= 2


def test_unknown_session():
    set_store(WorldStore())
    client = TestClient(app)
    r = client.get("/sessions/nope")
    assert r.status_code == 404
