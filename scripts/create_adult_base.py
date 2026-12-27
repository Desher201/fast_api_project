import asyncio
from pathlib import Path
from setting import Setting
import aiosqlite

setting = Setting()
DB_PATH = Path(setting.app.db)

async def create_db():
    async with aiosqlite.connect(DB_PATH) as con:

        await con.execute("CREATE TABLE IF NOT EXISTS users "
                    "(id TEXT NOT NULL,"
                    " username TEXT NOT NULL UNIQUE,"
                    " role TEXT NOT NULL)"
                    )

        await con.execute(
            "CREATE TABLE IF NOT EXISTS embeddings ("
            "username TEXT NOT NULL,"
            "image BLOB NOT NULL,"
            "embedding BLOB NOT NULL,"
            "FOREIGN KEY (username) REFERENCES users(username)"
            "ON DELETE CASCADE "
            "ON UPDATE CASCADE "
            ")"
        )
        await con.commit()
if __name__ == "__main__":
    asyncio.run(create_db())