"""Serve the directory and the original API from the same origin."""

from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from main import app

ROOT = Path(__file__).resolve().parent
app.mount("/assets", StaticFiles(directory=ROOT / "assets"), name="front-assets")


@app.get("/", include_in_schema=False)
@app.get("/users/{user_id}", include_in_schema=False)
async def directory():
    return FileResponse(ROOT / "index.html", headers={"Cache-Control": "no-cache"})
