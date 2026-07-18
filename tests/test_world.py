from aidungeon.dm import respond
from aidungeon.world import WorldStore


def test_create_and_update_session():
    store = WorldStore()
    s = store.create_session("abc", "Aria")
    assert s["player_name"] == "Aria"
    assert s["location"] == "tavern"
    updated = store.update_session("abc", location="forest", hp=15)
    assert updated["location"] == "forest"
    assert updated["hp"] == 15


def test_log_turn_history():
    store = WorldStore()
    store.create_session("x", "Bob")
    store.log_turn("x", "look", "You see a tavern.")
    hist = store.history("x")
    assert len(hist) == 1
    assert hist[0]["player_input"] == "look"


def test_dm_look():
    text, updates = respond("look around", {"location": "tavern", "hp": 20, "inventory": []})
    assert "tavern" in text.lower()
    assert updates == {}


def test_dm_go_forest():
    text, updates = respond("go forest", {"location": "tavern", "hp": 20, "inventory": []})
    assert updates.get("location") == "forest"
    assert "forest" in text.lower()


def test_dm_take_item():
    _, updates = respond("take sword", {"location": "tavern", "hp": 20, "inventory": []})
    assert "sword" in updates.get("inventory", [])[0]
