from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3
from datetime import datetime

app = FastAPI(title="Tiny Coordinate Store with SQLite + Timestamp")

DB_FILE = "coords.db"

# Coordinate model
class Coordinate(BaseModel):
    customer_id: int
    lat: float
    lon: float

# Initialize database
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS coordinates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            lat REAL NOT NULL,
            lon REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Helper functions
def add_coord(coord: Coordinate):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    timestamp = datetime.utcnow().isoformat()
    cursor.execute(
        "INSERT INTO coordinates (customer_id, lat, lon, timestamp) VALUES (?, ?, ?, ?)",
        (coord.customer_id, coord.lat, coord.lon, timestamp)
    )
    conn.commit()
    conn.close()
    return {"customer_id": coord.customer_id, "lat": coord.lat, "lon": coord.lon, "timestamp": timestamp}

def get_last_10_by_customer(customer_id: int) -> List[dict]:
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, lat, lon, timestamp
        FROM coordinates
        WHERE customer_id = ?
        ORDER BY timestamp DESC
        LIMIT 10
    ''', (customer_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{"id": row[0], "lat": row[1], "lon": row[2], "timestamp": row[3]} for row in rows]

# Routes
@app.get("/")
def root():
    return {"message": "Tiny Coordinate Store with timestamp"}

@app.post("/coordinates")
def create_coordinate(coord: Coordinate):
    return add_coord(coord)

@app.get("/coordinates/{customer_id}")
def read_coordinates(customer_id: int):
    last_10 = get_last_10_by_customer(customer_id)
    if not last_10:
        raise HTTPException(status_code=404, detail="No records found for this customer")
    return last_10
