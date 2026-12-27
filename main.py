from fastapi import FastAPI, HTTPException
import uvicorn
from routers import user_adult_router
from setting import Setting

app = FastAPI()
setting = Setting()

app.include_router(user_adult_router)

if __name__ == "__main__":
    uvicorn.run(app="main:app", host=setting.app.host, port=setting.app.port)
