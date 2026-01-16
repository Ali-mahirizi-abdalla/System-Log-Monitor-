# database.py
import sqlite3

DB_NAME = "logs.db"

def get_conn():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_conn()
    c = conn.cursor()
    # suspicious logs
    c.execute("""
        CREATE TABLE IF NOT EXISTS suspicious_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip TEXT,
            count INTEGER,
            first_seen TEXT,
            last_seen TEXT,
            examples TEXT,
            recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # alerts table to track emailed alerts (avoid duplicates)
    c.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip TEXT UNIQUE,
            alert_sent INTEGER DEFAULT 0,
            last_alerted_at DATETIME
        )
    """)
    conn.commit()
    conn.close()

def save_suspicious(ip, count, first_seen, last_seen, examples):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO suspicious_logs (ip, count, first_seen, last_seen, examples)
        VALUES (?, ?, ?, ?, ?)
    """, (ip, count, first_seen, last_seen, "\n".join(examples)))
    conn.commit()
    conn.close()

def alert_exists(ip):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT alert_sent FROM alerts WHERE ip = ?", (ip,))
    row = c.fetchone()
    conn.close()
    return bool(row and row[0] == 1)

def mark_alert_sent(ip):
    conn = get_conn()
    c = conn.cursor()
    import datetime
    now = datetime.datetime.utcnow().isoformat()
    # upsert style: try update, else insert
    c.execute("UPDATE alerts SET alert_sent = 1, last_alerted_at = ? WHERE ip = ?", (now, ip))
    if c.rowcount == 0:
        c.execute("INSERT INTO alerts (ip, alert_sent, last_alerted_at) VALUES (?, 1, ?)", (ip, now))
    conn.commit()
    conn.close()

