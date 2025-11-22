"""
Add dependencies column to tasks table.
Run this script to migrate the database.
"""
import asyncio

from sqlalchemy import text

from maosm.orchestrator.db.sqlite_client import get_engine


async def migrate():
    engine = get_engine()

    async with engine.begin() as conn:
        # Check if column exists
        result = await conn.execute(text("PRAGMA table_info(tasks)"))
        columns = [row[1] for row in result.fetchall()]

        if "dependencies" not in columns:
            print("Adding 'dependencies' column to tasks table...")
            await conn.execute(text("ALTER TABLE tasks ADD COLUMN dependencies TEXT DEFAULT '[]'"))
            print("✓ Column added successfully!")
        else:
            print("✓ Column already exists!")

    print("Migration complete!")

if __name__ == "__main__":
    asyncio.run(migrate())
