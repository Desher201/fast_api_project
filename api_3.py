from fastapi import FastAPI, HTTPException
from users import user_router

app = FastAPI()

app.include_router(user_router)

