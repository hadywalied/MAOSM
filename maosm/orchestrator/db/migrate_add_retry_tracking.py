"""
Migration script to add retry_count and last_error columns to tasks table.
Run this script to update the database schema.
"""
import asyncio
from pathlib import Path

import aiosqlite


async def migrate():
    db_path = Path(__file__).parent.parent.parent.parent / "storage" / "maosm.db"

    async with aiosqlite.connect(db_path) as db:
        # Check if columns already exist
        cursor = await db.execute("PRAGMA table_info(tasks)")
        columns = await cursor.fetchall()
        column_names = [col[1] for col in columns]

        if "retry_count" not in column_names:
            print("Adding retry_count column...")
            await db.execute("ALTER TABLE tasks ADD COLUMN retry_count INTEGER DEFAULT 0")
            print("✓ Added retry_count column")
        else:
            print("retry_count column already exists")

        if "last_error" not in column_names:
            print("Adding last_error column...")
            await db.execute("ALTER TABLE tasks ADD COLUMN last_error TEXT")
            print("✓ Added last_error column")
        else:
            print("last_error column already exists")

        await db.commit()
        print("\n✓ Migration complete!")

if __name__ == "__main__":
    asyncio.run(migrate())
