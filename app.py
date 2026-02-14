import os
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from datetime import datetime
import sqlite3
import threading

_db_lock = threading.Lock()
app = FastAPI()
relay_state = "off"
DB_PATH = os.environ.get('DB_PATH', 'data.db')

def get_connection():
    with _db_lock:
        conn = sqlite3.connect(DB_PATH, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

ALLOWED_ORIGINS = os.environ.get('ALLOWED_ORIGINS', 'http://localhost:5173,http://localhost:5000').split(',')

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/maris")
async def maris():
    return {"message": "chaina."}


@app.get("/relay-state")
async def relay_s():
    return relay_state

@app.get("/relay/{state}")
async def relay(state: str):
    global relay_state
    relay_state = state
    return {"message": f"changed state to {state}."}

@app.get("/data")
def get_all_data():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM sensor_data")
    data = c.fetchall()
    conn.close()
    return {"data": [dict(row) for row in data]}

@app.get("/sensor-data/{temp}/{hum}/{mois}/{lig}")
def store_sensor_data(temp: float, hum: float, mois: float, lig: float):
    print(temp, hum, mois, lig)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS sensor_data (timestamp TEXT, temperature REAL, humidity REAL, moisture REAL, light REAL)''')
    c.execute("INSERT INTO sensor_data (timestamp, temperature, humidity, moisture, light) VALUES (?, ?, ?, ?, ?)", 
              (timestamp, temp, hum, mois, lig)
        )
    conn.commit()
    conn.close()
    return {"message": "Sensor data stored successfully."}
