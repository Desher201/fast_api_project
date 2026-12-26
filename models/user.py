from pydantic import BaseModel, Field
import uuid
from typing import Optional


class BaseUser(BaseModel):
    name: str | None = Field(min_length=2, max_length=50, description="User's name", default=None)
    surname: str | None = Field(min_length=2, max_length=50, description="User's name", default=None)
    age: int | None = Field(ge=0, le=100, description="User's age", default=None)


class UserCreate(BaseUser):
    id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()))


class UserUpdate(BaseUser):
    pass


class UserResponse(BaseUser):
    id: Optional[str] = ""
