import sqlite3
from pathlib import Path

DB_PATH = Path("storage/maosm.db")

def migrate():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        return

    print(f"Migrating database at {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if column exists
        cursor.execute("PRAGMA table_info(plans)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if 'status' in columns:
            print("Column 'status' already exists in 'plans' table.")
        else:
            print("Adding column 'status' to 'plans' table...")
            cursor.execute("ALTER TABLE plans ADD COLUMN status TEXT DEFAULT 'created'")
            conn.commit()
            print("Column added successfully.")
            
    except Exception as e:
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
