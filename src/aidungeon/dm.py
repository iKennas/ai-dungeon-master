"""Deterministic dungeon master stub — no network required."""

from __future__ import annotations

import re
from typing import Any


def respond(player_input: str, state: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Return DM narration and updated world fields."""
    text = player_input.strip().lower()
    location = state.get("location", "tavern")
    hp = int(state.get("hp", 20))
    inventory: list[str] = list(state.get("inventory", []))
    updates: dict[str, Any] = {}

    if not text:
        return "The dungeon master waits. Say something.", {}

    if "look" in text or "where" in text:
        return _describe(location), {}

    if "go " in text or text.startswith("enter"):
        dest = _parse_destination(text, location)
        updates["location"] = dest
        return f"You move to the {dest}. {_describe(dest)}", updates

    if "take" in text:
        item = _parse_item(text)
        if item:
            inventory.append(item)
            updates["inventory"] = inventory
            return f"You pick up the {item}.", updates
        return "Take what?", {}

    if "attack" in text:
        hp = max(0, hp - 3)
        updates["hp"] = hp
        if hp == 0:
            return "A goblin lands a nasty hit. You collapse.", updates
        return "You trade blows with a goblin. (-3 hp)", updates

    if "heal" in text or "rest" in text:
        hp = min(20, hp + 5)
        updates["hp"] = hp
        return "You catch your breath. (+5 hp)", updates

    return (
        f"At the {location}, the world reacts to: {player_input!r}. "
        "Try look, go <place>, take <item>, attack, or rest.",
        {},
    )


def _describe(location: str) -> str:
    scenes = {
        "tavern": "A smoky tavern. A rusty sword leans in the corner.",
        "forest": "Dark pines. Something rustles.",
        "dungeon": "Damp stone. A goblin snarls.",
    }
    return scenes.get(location, f"You are at the {location}.")


def _parse_destination(text: str, current: str) -> str:
    places = ["tavern", "forest", "dungeon"]
    for p in places:
        if p in text and p != current:
            return p
    return current


def _parse_item(text: str) -> str | None:
    m = re.search(r"take\s+(?:the\s+)?(\w+)", text)
    if m:
        return m.group(1)
    if "sword" in text:
        return "rusty sword"
    return None
