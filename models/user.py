import uuid
from typing import Literal
from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str | None = Field(min_length=4, max_length=20, default=None)
    role: Literal["Enemy","Friend"]
class UserUpdate(UserCreate):
    username: str | None = None
    role: Literal["Enemy","Friend"]
