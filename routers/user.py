import base64
import threading
import uuid

import cv2
import numpy as np
from scripts.add_image import return_image
from fastapi import APIRouter, HTTPException, UploadFile
import asyncio
import aiosqlite
from setting import Setting
from models.user import UserCreate, UserUpdate

setting = Setting()
router = APIRouter(
    prefix="/user",
    tags=["user"],
)


@router.get("")
async def list_users(limit: int = 5, username: str | None = None) -> list[dict]:
    async with aiosqlite.connect(setting.app.sql_db_path) as conn:
        conn.row_factory = aiosqlite.Row
        if username:
            # SQLite's built-in lower() only handles ASCII. Match literal substrings.
            await conn.create_function("casefold", 1, str.casefold)
            users = await conn.execute(
                "SELECT * FROM users WHERE instr(casefold(username), ?) > 0 LIMIT ?",
                (username.casefold(), limit),
            )
        else:
            users = await conn.execute("SELECT * FROM users LIMIT ?", (limit,))
        return [dict(row) for row in await users.fetchall()]


@router.get("/{user_id}")
async def get_user(user_id: str) -> dict:
    async with aiosqlite.connect(setting.app.sql_db_path) as conn:
        conn.row_factory = aiosqlite.Row

        user = await conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))

        user = await user.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return dict(user)


@router.get("/by-name/{username}")
async def get_user_by_name(username: str) -> dict:
    async with aiosqlite.connect(setting.app.sql_db_path) as conn:
        conn.row_factory = aiosqlite.Row

        user = await conn.execute("SELECT * FROM users WHERE username = ?", (username,))

        user = await user.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return dict(user)


@router.post("/users")
async def create_user(user: UserCreate) -> dict:
    username = user.model_dump().get("username")
    role = user.model_dump().get("role")
    user_id = str(uuid.uuid4())
    async with aiosqlite.connect(setting.app.sql_db_path) as conn:
        try:
            await conn.execute("""
                               INSERT INTO users
                                   (id, username, role)
                               VALUES (?, ?, ?)
                               """,
                               (user_id, username, role)
                               )
        except aiosqlite.IntegrityError:
            raise HTTPException(status_code=404, detail="User already exists")
        await conn.commit()
        return {"id": user_id, "username": username, "role": role}


@router.post("/users/{user_id}/img")
async def add_user_image(user_id: str, images: list[UploadFile]) -> dict:
    saves = []
    for img in images:
        image_bytes = await img.read()
        img = cv2.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image")
        try:
            embedding, img = await asyncio.to_thread(return_image, img)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
        embedding_id = str(uuid.uuid4())
        saves.append((embedding_id, user_id, embedding, img))

    async with aiosqlite.connect(setting.app.sql_db_path) as conn:
        await conn.execute("""PRAGMA foreign_keys = ON""")
        await conn.executemany("""INSERT INTO embeddings (embedding_id, user_id, embedding, image)
                                  VALUES (?, ?, ?, ?) """,
                               saves)
        await conn.commit()
        return {"status": "success"}


@router.patch("/{user_id}")
async def update_user(user_id: str, user: UserUpdate) -> dict:
    async with aiosqlite.connect(setting.app.sql_db_path) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute(
            """UPDATE users
               SET username = COALESCE(?, username), role = COALESCE(?, role)
               WHERE id = ?
               RETURNING id, username, role""",
            (user.username, user.role, user_id),
        )
        updated = await cursor.fetchone()
        if updated is None:
            raise HTTPException(status_code=404, detail="User not found")
        await conn.commit()
        return dict(updated)


@router.delete("/users/{user_id}")
async def delete_user(user_id: str) -> dict:
    async with aiosqlite.connect(setting.app.sql_db_path) as conn:
        # SQLite enables ON DELETE CASCADE per connection, before the transaction.
        await conn.execute("PRAGMA foreign_keys = ON")
        cursor = await conn.execute("""DELETE
                                       FROM users
                                       WHERE id = ?""", (user_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
        await conn.commit()
        return {"status": "success"}


@router.delete("/{embedding_id}")
async def delete_embedding(embedding_id: str) -> dict:
    async with aiosqlite.connect(setting.app.sql_db_path) as conn:
        cursor = await conn.execute("""
                                    DELETE
                                    FROM embeddings
                                    WHERE embedding = ?""",
                                    (embedding_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Embedding not found")
        await conn.commit()
        return {"status": "success"}
