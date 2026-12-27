from routers.user_adult import router as user_adult_router
from fastapi import FastAPI

app = FastAPI()

app.include_router(user_adult_router)

