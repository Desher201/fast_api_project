import asyncio
import random
import uuid
from pathlib import Path
from setting import Setting
import aiosqlite
import numpy as np
import cv2

setting = Setting()
DB_PATH = setting.app.db

USERS_COUNT = 20
EMBEDDING_SIZE = 512

ROLES = ["admin", "user", "guest"]


async def seed_db():
    async with aiosqlite.connect(DB_PATH) as con:
        await con.execute("PRAGMA foreign_keys = ON")

        for i in range(USERS_COUNT):

            user_id = str(uuid.uuid4())
            username = f"user_{i + 1}"
            role = random.choice(ROLES)

            await con.execute("""
                INSERT INTO users (id, username, role)
                VALUES (?, ?, ?)
            """, (user_id, username, role))

            for _ in range(random.randint(1, 5)):

                # Генерация случайного эмбеддинга
                embedding = np.random.randn(
                    EMBEDDING_SIZE
                ).astype(np.float32)

                embedding /= np.linalg.norm(embedding)

                embedding_bytes = embedding.tobytes()

                # Генерация случайного изображения
                image = np.random.randint(
                    0, 256,
                    (112, 112, 3),
                    dtype=np.uint8
                )

                _, encoded_image = cv2.imencode(".jpg", image)

                image_bytes = encoded_image.tobytes()

                await con.execute("""
                    INSERT INTO embeddings
                    (username, image, embedding)
                    VALUES (?, ?, ?)
                """, (username, image_bytes, embedding_bytes))

        await con.commit()

        print(f"Successfully created {USERS_COUNT} users")


if __name__ == "__main__":
    asyncio.run(seed_db())