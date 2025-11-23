import sqlite3
from maosm.orchestrator.config import settings

def check_columns():
    db_path = settings.DB_PATH
    print(f"Checking columns in {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("PRAGMA table_info(tasks)")
        columns = [info[1] for info in cursor.fetchall()]
        print(f"Columns in tasks table: {columns}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    check_columns()
