import aiosqlite
from fastapi import APIRouter, HTTPException
from models import UserUpdate, UserCreate, UserResponse, ApiResponse

user_router = APIRouter(
    tags=["UsersAPI"],
    prefix="/users",
)


@user_router.get("")
async def get_users(limit: int = 25) -> ApiResponse:
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row

        cursor = await con.execute("SELECT * FROM users LIMIT ?", (limit,))
        users = await cursor.fetchall()

        return ApiResponse(message = f"Get {limit} users", data=[UserResponse(**dict(i)) for i in users])


@user_router.get("/{user_id}")
async def get_user(user_id: str) -> ApiResponse:
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row

        cursor = await con.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user =  await cursor.fetchone()

        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        user_prep = UserResponse(**dict(user))
        return ApiResponse(message = f"Get user {user_prep.id}", data=user_prep)



@user_router.post("")
async def create_user(user: UserCreate) -> ApiResponse:
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row

        await con.execute("INSERT INTO users (id,name,surname,age) VALUES (?,?,?,?)",
                          (user.id, user.name, user.surname, user.age))
        await con.commit()
        return ApiResponse(message = f"Create user {user.id}", data=user)



@user_router.patch("/{user_id}")
async def update_user(user_id: str, user_new: UserUpdate) -> ApiResponse:
    async with aiosqlite.connect("database.db") as con:
        con.row_factory = aiosqlite.Row
        cursor = await con.execute("SELECT * FROM USERS WHERE id = ?", (user_id,))
        user_old = await cursor.fetchone()
        if user_old is None:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_old = dict(user_old)

        user_old.update(user_new.model_dump(
            exclude_none=True,
            exclude_unset=True,
        ))

        await con.execute(f"UPDATE USERS SET name = ?, surname = ?, age = ? WHERE id = ?", (user_old.name, user_old.surname, user_old.age, user_old.id))
        await con.commit()

        return ApiResponse(message = f"Update user {user_old.id}", data=UserResponse(**user_old))


@user_router.delete("/{user_id}")
async def delete_user(user_id: str) -> ApiResponse:
    async with aiosqlite.connect("database.db") as con:
        cursor = await con.execute("DELETE FROM users WHERE id = ?", (user_id,))
        await con.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
        return ApiResponse(message = f"Delted user {user_id}", data={})
