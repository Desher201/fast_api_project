import uvicorn

from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

ROOT = Path(__file__).resolve().parent
app.mount("/assets", StaticFiles(directory=ROOT / "assets"), name="front-assets")


@app.get("/", include_in_schema=False)
@app.get("/users/{user_id}", include_in_schema=False)
async def directory():
    return FileResponse(ROOT / "index.html", headers={"Cache-Control": "no-cache"})


if __name__ == "__main__":
    uvicorn.run(app="front:app", host="localhost", port=8001)
