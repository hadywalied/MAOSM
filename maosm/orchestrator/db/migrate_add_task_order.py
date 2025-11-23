import asyncio
from sqlalchemy import text
from maosm.orchestrator.config import settings

async def migrate():
    """
    Add 'order' column to tasks table.
    """
    import sqlite3
    db_path = settings.DB_PATH
    
    print(f"Migrating database at {db_path}...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if column exists
        cursor.execute("PRAGMA table_info(tasks)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if 'display_order' not in columns:
            print("Adding 'display_order' column to tasks table...")
            cursor.execute("ALTER TABLE tasks ADD COLUMN display_order INTEGER DEFAULT 0")
            conn.commit()
            print("Migration successful.")
        else:
            print("'display_order' column already exists.")
            
    except Exception as e:
        print(f"Migration failed: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    asyncio.run(migrate())
