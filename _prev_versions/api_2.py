import uuid

import aiosqlite

from fastapi import FastAPI, HTTPException, Query
import pydantic
import asyncio

from pydantic import Field

app = FastAPI()


@app.get("/users")
async def get_users(limit: int = 25):
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row

        cursor = await con.execute("SELECT * FROM users LIMIT ?", (limit,))
        users = await cursor.fetchall()

        return [dict(i) for i in users]


@app.get("/users/{user_id}")
async def get_user(user_id: str):
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row

        cursor = await con.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user_1 = await cursor.fetchone()

        if user_1 is None:
            raise HTTPException(status_code=404, detail="User not found")

        return dict(user_1)


class UserCreate(pydantic.BaseModel):
    name: str = Field(max_length=50, min_length=2)
    surname: str = Field(max_length=50, min_length=2)
    age: int = Query(ge=0, le=100)


@app.post("/users")
async def create_user(user: UserCreate):
    async with aiosqlite.connect("database.db") as con:
        user_id = str(uuid.uuid4())
        await con.execute("INSERT INTO users (id,surname,name,age) VALUES (?,?,?,?)",
                          (user_id, user.surname, user.name, user.age))
        await con.commit()
        return dict(id=user_id, name=user.name, surname=user.surname, age=user.age)


@app.delete("/users/{user_id}")
async def delete_user(user_id: str):
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row
        cursor = await con.execute("DELETE FROM users WHERE id = ?", (user_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
        await con.commit()
        return {'message': f'User {user_id} deleted'}
