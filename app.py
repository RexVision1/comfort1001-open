"""A small generic FastAPI application for local use and modification."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse


ROOT = Path(__file__).resolve().parent
app = FastAPI(title="Comfort1001 Application", version="1.0.0")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/echo")
def echo(message: str = "Hello"):
    return {"message": message}
