import asyncio
import random
import uuid
from typing import get_args

import aiosqlite
import numpy as np
import cv2

from models.user import Role
from setting import Setting

setting = Setting()

USERS_COUNT = 100
EMBEDDINGS_PER_USER = 5
ROLES = get_args(Role)


async def generate_db():
    async with aiosqlite.connect(setting.app.sql_db_path) as con:
        await con.execute("PRAGMA foreign_keys = ON")

        for i in range(USERS_COUNT):
            user_id = str(uuid.uuid4())
            username = f"user_{i + 1}"
            role = random.choice(ROLES)

            await con.execute("""
                INSERT INTO users (id, username, role)
                VALUES (?, ?, ?)
            """, (user_id, username, role))

            for _ in range(EMBEDDINGS_PER_USER):
                embedding = np.random.rand(512).astype(np.float32)
                embedding /= np.linalg.norm(embedding)

                image = np.zeros((112, 112, 3), dtype=np.uint8)
                _, image_bytes = cv2.imencode(".jpg", image)
                embedding_id = str(uuid.uuid4())
                await con.execute("""
                    INSERT INTO embeddings (embedding_id,user_id, image, embedding)
                    VALUES (?, ?, ?, ?)
                """, (
                    embedding_id,
                    user_id,
                    image_bytes.tobytes(),
                    embedding.tobytes()
                ))

        await con.commit()

    print(f"Created {USERS_COUNT} users")
    print(f"Created {USERS_COUNT * EMBEDDINGS_PER_USER} embeddings")


if __name__ == "__main__":
    asyncio.run(generate_db())
