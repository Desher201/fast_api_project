import uuid
from typing import Optional

import aiosqlite
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

user_router = APIRouter(
    tags=["users"],
    prefix="/users",
)


@user_router.get("/")
async def get_users(limit: int = 25):
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row

        cursor = await con.execute("SELECT * FROM users LIMIT ?", (limit,))
        users = await cursor.fetchall()

        return [dict(i) for i in users]


@user_router.get("/{user_id}")
async def get_user(user_id: str):
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row

        cursor = await con.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user_1 = await cursor.fetchone()

        if user_1 is None:
            raise HTTPException(status_code=404, detail="User not found")

        return dict(user_1)


class CreateUser(BaseModel):
    id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str | None = Field(min_length=2, max_length=50, description="User's name", default=None)
    surname: str | None = Field(min_length=2, max_length=50, description="User's surname", default=None)
    age: int | None = Field(ge=0, le=100, description="User's age", default=None)


@user_router.post("/")
async def create_user(user: CreateUser):
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row

        await con.execute("INSERT INTO users (id,name,surname,age) VALUES (?,?,?,?)",
                          (user.id, user.name, user.surname, user.age))
        await con.commit()
        return dict(id=user.id, name=user.name, surname=user.surname, age=user.age)


class UpdateUser(BaseModel):
    name: str | None = Field(min_length=2, max_length=50, description="User's name", default=None)
    surname: str | None = Field(min_length=2, max_length=50, description="User's name", default=None)
    age: int | None = Field(ge=0, le=100, description="User's age", default=None)


@user_router.patch("/{user_id}")
async def update_user(user_id: str, user: UpdateUser):
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row
        cursor = await con.execute("SELECT * FROM USERS WHERE id = ?", (user_id,))
        user_1 = await cursor.fetchone()
        if user_1 is None:
            raise HTTPException(status_code=404, detail="User not found")
        user_1 = dict(user_1)
        user_1.update(user.model_dump(
            exclude_none=True,
            exclude_unset=True,
        ))

        await con.execute(f"UPDATE USERS SET name = ?, surname = ?, age = ? WHERE id = ?", (user.name, user.surname, user.age, user_id))
        await con.commit()

        return user_1


@user_router.delete("/{user_id}")
async def delete_user(user_id: str):
    async with aiosqlite.connect("database.db") as con:
        cursor = await con.execute("DELETE FROM users WHERE id = ?", (user_id,))
        await con.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
        return {"message": f"User {user_id} deleted successfully"}

