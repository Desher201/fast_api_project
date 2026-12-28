from typing import Annotated, Literal

from pydantic import BaseModel, Field

Role = Literal["Friend", "Enemy"]
Username = Annotated[str, Field(min_length=4, max_length=20)]


class UserCreate(BaseModel):
    username: Username
    role: Role


class UserUpdate(BaseModel):
    username: Username | None = None
    role: Role | None = None
