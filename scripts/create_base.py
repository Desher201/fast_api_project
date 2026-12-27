import asyncio
from pathlib import Path
from setting import Setting
import aiosqlite

setting = Setting()

async def create_db():
    async with aiosqlite.connect(setting.app.sql_db_path) as con:

        await con.execute("CREATE TABLE IF NOT EXISTS users "
                    "(id TEXT NOT NULL UNIQUE,"
                    " username TEXT NOT NULL UNIQUE,"
                    " role TEXT NOT NULL)"
                    )

        await con.execute(
            "CREATE TABLE IF NOT EXISTS embeddings ("
            "id TEXT NOT NULL,"
            "image BLOB NOT NULL,"
            "embedding BLOB NOT NULL,"
            "FOREIGN KEY (id) REFERENCES users(id)"
            "ON DELETE CASCADE "
            "ON UPDATE CASCADE "
            ")"
        )
        await con.commit()
if __name__ == "__main__":
    asyncio.run(create_db())
