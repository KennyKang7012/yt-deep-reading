import sqlite3
import json

def check_db():
    try:
        conn = sqlite3.connect('data/db.sqlite')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT id, status, current_step, error_message FROM notes ORDER BY created_at DESC LIMIT 5")
        rows = cursor.fetchall()
        for row in rows:
            print(dict(row))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_db()
