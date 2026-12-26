from pydantic import BaseModel
from .user import UserResponse

class ApiResponse(BaseModel):
    message: str
    data: list | UserResponse | dict