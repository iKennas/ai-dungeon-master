# ai-dungeon-master

A tiny **stateful text RPG** API. FastAPI + SQLite world state, with a
**deterministic DM stub** so you can play and test without an API key.

I wanted a weekend project that feels like an old Zork session but stores
every turn so you can resume mid-adventure.

## Install

```bash
pip install -e ".[dev]"
```

## Run

```bash
aidungeon --port 8000
# or: uvicorn aidungeon.app:app --reload
```

## Play

```bash
# start a session
curl -s -X POST localhost:8000/sessions -H 'Content-Type: application/json' \
  -d '{"player_name":"Aria"}' | jq .

# take an action (use session_id from above)
curl -s -X POST localhost:8000/sessions/SESSION_ID/action \
  -H 'Content-Type: application/json' \
  -d '{"input":"look"}' | jq .

curl -s -X POST localhost:8000/sessions/SESSION_ID/action \
  -d '{"input":"go forest"}' | jq .
```

Try `look`, `go forest`, `take sword`, `attack`, `rest`.

World state (location, hp, inventory) lives in SQLite. The DM stub is
rule-based; swap in a real LLM later by replacing `aidungeon.dm.respond`.

## Layout

```
src/aidungeon/
  app.py      FastAPI routes
  world.py    SQLite session + turn log
  dm.py       offline DM stub
  cli.py      uvicorn entrypoint
tests/
```

## Tests

```bash
pytest -q
```

## License

MIT — see [LICENSE](LICENSE).
