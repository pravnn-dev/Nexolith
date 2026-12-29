import sqlite3
import json
from datetime import datetime

DB_NAME = "nexolith_debates.db"

def init_db():
    """Creates the SQLite database and debates table if they don't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS debates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            topic TEXT,
            researcher TEXT,
            critic TEXT,
            rebuttal TEXT,
            risk_reviewer TEXT,
            cost_analyzer TEXT,
            judge_verdict TEXT,
            timings_json TEXT,
            total_time REAL
        )
        """
    )
    conn.commit()
    conn.close()

def save_debate(topic, res_text, crit_text, reb_text, risk_text, cost_text, judge_text, timings):
    """Saves a completed 6-agent debate into SQLite."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_time = round(sum(timings.values()), 2)
    cursor.execute(
        """
        INSERT INTO debates (
            timestamp, topic, researcher, critic, rebuttal,
            risk_reviewer, cost_analyzer, judge_verdict, timings_json, total_time
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            timestamp,
            topic,
            res_text,
            crit_text,
            reb_text,
            risk_text,
            cost_text,
            judge_text,
            json.dumps(timings),
            total_time,
        ),
    )
    conn.commit()
    conn.close()

def get_all_debates():
    """Fetches all saved debates ordered from newest to oldest."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM debates ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def delete_debate(debate_id):
    """Deletes a specific saved debate by ID."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM debates WHERE id = ?", (debate_id,))
    conn.commit()
    conn.close()
