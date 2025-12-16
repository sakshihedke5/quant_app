import sqlite3
import pandas as pd

conn = sqlite3.connect("ticks.db", check_same_thread=False)

def init_db():
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ticks (
            timestamp INTEGER,
            symbol TEXT,
            price REAL,
            qty REAL
        )
    """)
    conn.commit()

def store_tick(tick):
    conn.execute(
        "INSERT INTO ticks VALUES (?, ?, ?, ?)",
        (tick["timestamp"], tick["symbol"], tick["price"], tick["qty"])
    )
    conn.commit()

def load_ticks(symbol, limit=5000):
    df = pd.read_sql(
        f"""
        SELECT * FROM ticks
        WHERE symbol='{symbol}'
        ORDER BY timestamp DESC
        LIMIT {limit}
        """,
        conn
    )
    if df.empty:
        return df
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    return df.sort_values("timestamp")
