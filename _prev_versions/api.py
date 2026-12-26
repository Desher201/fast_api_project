import asyncio
import random

from fastapi import FastAPI, HTTPException, Query

from pydantic import BaseModel, Field

from typing import Literal, Optional

app = FastAPI()

# @app.get("/")
# async def root():
#     return {"message": "Hello World"}
#
# @app.get("/users")
# async def get_users():
#     return ["Artem","Max","Vasiliy"]
#
# @app.get("/status")
# async def get_status():
#     return {"status":"ok"}
#
# @app.get("/slow")
# async def get_slow():
#     print("slow")
#     await asyncio.sleep(10)
#     print("end slow")
#     return {"message":"slow"}


# @app.get("/hello")
# async def hello():
#     return "Hello World"
#
# @app.get("/users")
# async def get_users():
#     return {"users":[
#         {"id":1,"name":"Artem"},
#         {"id":2,"name":"Anton"},
#         {"id":3,"name":"Bob"},
#         {"id":4,"name":"Carol"},
#         {"id":5,"name":"David"},
#                      ]}
# @app.get("/info")
# async def get_info():
#     return {"ASGI":"Uvicorn","FastAPI CLI version":"0.0.34"}
#
# @app.get("/slow")
# async def get_slow():
#     await asyncio.sleep(5)
#     return "slow"


names = [
    "Александр",
    "Мария",
    "Максим",
    "Анна",
    "Дмитрий",
    "Елена",
    "Артём",
    "Ольга",
    "Иван",
    "Наталья",
    "Михаил",
    "Татьяна",
    "Даниил",
    "Екатерина",
    "Андрей",
    "Юлия",
    "Кирилл",
    "Светлана",
    "Егор",
    "Виктория"
]

surnames = [
    "Смирнов",
    "Иванова",
    "Кузнецов",
    "Соколова",
    "Попов",
    "Лебедева",
    "Козлов",
    "Новикова",
    "Морозов",
    "Петрова",
    "Волков",
    "Соловьёва",
    "Васильев",
    "Зайцева",
    "Павлов",
    "Семёнова",
    "Голубев",
    "Виноградова",
    "Богданов",
    "Воробьёва"
]

users = [{"id": i,
          "name": random.choice(names),
          "surname": random.choice(surnames),
          } for i in range(100)]


@app.get("/user/{user_id}")
async def get_user(user_id: int):
    try:
        for i in users:
            if i["id"] == user_id:
                return i
    except IndexError:
        raise HTTPException(status_code=404, detail="User not found")
    raise HTTPException(status_code=404, detail="User not found")


@app.get("/users")
async def get_users(limit: int = Query(default=5, ge=1, le=100)):
    return users[:limit]


@app.get("/search")
async def get_user_name(name: str, surname: str):
    for user in users:
        if user["surname"] == surname and user["name"] == name:
            return user
    raise HTTPException(detail="User not found", status_code=404)


@app.get("/calculate")
async def calculate(a: int, b: int,
                    operation: Literal["add", "div", "mul", "sub"] = "add"):
    if operation == "add":
        return a + b
    elif operation == "sub":
        return a - b
    elif operation == "mul":
        return a * b
    elif operation == "div":
        try:
            return a / b
        except ZeroDivisionError:
            raise HTTPException(status_code=400, detail="Zero Division Error")


class UserCrates(BaseModel):
    name: str
    surname: str
    id: Optional[int] = None


@app.post("/users", status_code=201)
async def create_user(user: UserCrates):
    # user = user.model_dump()
    # user.update({"id": int(len(users))})
    # users.append(user)
    # return user

    user.id = len(users) if user.id is None else user.id
    users.append(user.model_dump())
    return user

@app.put("/users/{user_id}", status_code=200)
async def update_user(user_id: int, data: UserCrates):
    for user in users:
        if user["id"] == user_id:
            user.update(data.model_dump())
            return user
    raise HTTPException(status_code=404, detail="User not found")


class UserUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=50,
    )
    surname: str | None = Field(
        default=None,
        min_length=2,
        max_length=50,
    )


@app.patch("/users/{user_id}", status_code=200)
async def update_user(user_id: int, data: UserUpdate):
    for user in users:
        if user["id"] == user_id:
            user.update(data.model_dump(
                exclude_unset=True,
                exclude_none=True,
            ))
            return user
    raise HTTPException(status_code=404, detail="User not found")


@app.delete("/users/{user_id}", status_code=200)
async def delete_user(user_id: int):
    for user in users:
        if user["id"] == user_id:
            users.remove(user)
            return {'message': 'User deleted'}
    raise HTTPException(status_code=404, detail="User not found")
