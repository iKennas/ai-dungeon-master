"""FastAPI app for the text RPG."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .dm import respond
from .world import WorldStore

app = FastAPI(title="ai-dungeon-master", version="0.1.0")
_store: WorldStore | None = None


def get_store() -> WorldStore:
    global _store
    if _store is None:
        _store = WorldStore()
    return _store


def set_store(store: WorldStore) -> None:
    global _store
    _store = store


class NewGameRequest(BaseModel):
    player_name: str = Field(min_length=1)


class ActionRequest(BaseModel):
    input: str = Field(min_length=1)


@app.post("/sessions")
def new_game(req: NewGameRequest) -> dict[str, Any]:
    store = get_store()
    session_id = uuid.uuid4().hex[:12]
    session = store.create_session(session_id, req.player_name)
    intro = (
        f"Welcome, {req.player_name}. You wake in a tavern. "
        "Type 'look' to survey the room."
    )
    store.log_turn(session_id, "[start]", intro)
    return {"session_id": session_id, "state": session, "narration": intro}


@app.get("/sessions/{session_id}")
def get_state(session_id: str) -> dict[str, Any]:
    store = get_store()
    try:
        session = store.get_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="session not found")
    return {"state": session, "history": store.history(session_id)}


@app.post("/sessions/{session_id}/action")
def take_action(session_id: str, req: ActionRequest) -> dict[str, Any]:
    store = get_store()
    try:
        session = store.get_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="session not found")

    narration, updates = respond(req.input, session)
    if updates:
        session = store.update_session(session_id, **updates)
    store.log_turn(session_id, req.input, narration)
    return {"narration": narration, "state": session}
