import base64
import threading
import uuid

import cv2
import numpy as np
from scripts.add_image import return_image
from fastapi import APIRouter, HTTPException, UploadFile
import asyncio
import aiosqlite

from models.user_adult import UserCreate

router = APIRouter(
    prefix="/user",
    tags=["user"],
)
db_path = r"E:\PythonProject\fast_api_project\data\database_adult.db"
@router.get("")
async def get_user(limit:int = 5):
    async with aiosqlite.connect(db_path) as conn:
        conn.row_factory = aiosqlite.Row
        users = await conn.execute("SELECT * FROM users LIMIT ?", (limit,))
        users = [dict(row)
                 for row in await users.fetchall()]
        return users
@router.get("/{user_id}")
async def get_user(user_id:str):
    async with aiosqlite.connect(db_path) as conn:
        conn.row_factory = aiosqlite.Row

        user = await conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))

        user = await user.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

# @router.get("/imgs/{name}")
# async def get_user(name:str):
#     async with aiosqlite.connect(db_path) as conn:
#         conn.row_factory = aiosqlite.Row
#
#         imgs = await conn.execute("SELECT image FROM embeddings WHERE username = ?", (name,))
#         imgs = await imgs.fetchall()
#
#         return [
#             base64.b64encode(img["image"]).decode("utf-8")
#             for img in imgs
#         ]


@router.post("/users")
async def create_user(user: UserCreate):
    username = user.model_dump().get("username")
    role = user.model_dump().get("role")
    user_id = str(uuid.uuid4())
    async with aiosqlite.connect(db_path) as conn:
        try:
            await conn.execute("""
                               INSERT INTO users 
                               (id, username, role) 
                               VALUES (?, ?, ?) 
                               """,
                               (user_id,username,role)
                               )
        except aiosqlite.IntegrityError:
            raise HTTPException(status_code=404, detail="User already exists")
        return {"id": user_id, "username": username, "role": role}


@router.post("/users/{user_name}/img")
async def add_user_image(user_name:str, images:list[UploadFile]):
        for img in images:
            image_bytes = await img.read()
            img = cv2.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                raise HTTPException(status_code=400, detail="Invalid image")
            try:
                embedding,img = await asyncio.to_thread(return_image, img)
            except Exception as e:
                raise HTTPException(status_code=400, detail=str(e))
            async with aiosqlite.connect(db_path) as conn:
                await conn.execute("""PRAGMA foreign_keys = ON""")
                await conn.execute("""INSERT INTO embeddings (username, embedding,image) VALUES (?, ?, ?) """,
                                   (user_name, embedding,img))
                await conn.commit()
            return {"status": "success"}
        raise (HTTPException(status_code=400, detail="Invalid image"))
@router.delete("/users/{username}")
async def delete_user(username:str):
    async with aiosqlite.connect(db_path) as conn:
        cursor = await conn.execute("""DELETE FROM users WHERE username = ?""",(username,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
        await conn.execute("""DELETE FROM embeddings WHERE username = ?""",(username,))
        await conn.commit()
        return {"status": "success"}
