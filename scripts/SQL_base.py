import random
import sqlite3
from pathlib import Path
import uuid



def generate_names(count: int = 100):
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
    users = [{"name": random.choice(names), "surname": random.choice(surnames), "age": random.randint(0, 100)} for _ in
             range(count)]
    return users


def start_db():
    con_path = Path("database.db")
    conn = sqlite3.connect("database.db")
    conn.execute(f"CREATE TABLE IF NOT EXISTS users (id TEXT,surname TEXT, name TEXT,age INTEGER)")
    conn.commit()
    return con_path


def generate_db(con_path):
    conn = sqlite3.connect(con_path)
    users = generate_names()
    for user in users:
        user = {"id": str(uuid.uuid4()), **user}
        conn.execute(f"INSERT INTO users VALUES (?,?,?,?)",tuple(user.values()))
    conn.commit()
    conn.close()

path = start_db()
generate_db(path)