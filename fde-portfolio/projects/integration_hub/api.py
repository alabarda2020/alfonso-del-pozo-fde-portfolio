import sqlite3, json, uuid
from datetime import datetime, timezone
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DB = "integration_events.db"
app = FastAPI(title="Enterprise Integration Hub", version="1.0.0",
              description="API demo para normalizar y registrar eventos empresariales.")

def database():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, external_id TEXT UNIQUE, source TEXT, event_type TEXT, email TEXT, department TEXT, payload TEXT, created_at TEXT, status TEXT)")
    c.commit()
    return c

class Event(BaseModel):
    external_id: str = Field(min_length=1, max_length=120)
    source: str = Field(min_length=1, max_length=80)
    event_type: str = Field(min_length=1, max_length=80)
    email: str | None = None
    department: str | None = None
    payload: dict[str, Any] = {}

@app.on_event("startup")
def startup():
    c = database()
    c.close()

@app.get("/health")
def health():
    return {"status":"ok","service":"enterprise-integration-hub"}

@app.post("/events")
def receive_event(event: Event):
    c = database()
    existing = c.execute("SELECT id,status FROM events WHERE external_id=?", (event.external_id,)).fetchone()
    if existing:
        c.close()
        return {"result":"duplicate_ignored","id":existing[0],"status":existing[1]}
    event_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    email = event.email.strip().lower() if event.email else None
    c.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?)", (
        event_id,event.external_id,event.source,event.event_type,email,
        event.department.strip() if event.department else None,
        json.dumps(event.payload,ensure_ascii=False),now,"received"))
    c.commit()
    c.close()
    return {"result":"accepted","id":event_id,"created_at":now}

@app.get("/events")
def list_events(limit: int = 100):
    if limit < 1 or limit > 500:
        raise HTTPException(400, "limit debe estar entre 1 y 500")
    c = database()
    c.row_factory = sqlite3.Row
    rows = c.execute("SELECT * FROM events ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    c.close()
    return [dict(row) for row in rows]

@app.get("/events/{event_id}")
def get_event(event_id: str):
    c = database()
    c.row_factory = sqlite3.Row
    row = c.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    c.close()
    if not row:
        raise HTTPException(404, "Evento no encontrado")
    return dict(row)
