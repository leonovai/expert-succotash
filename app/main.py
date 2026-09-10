"""FastAPI application factory and uvicorn entry point."""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import api, db, pages

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TESTS_DIR = BASE_DIR / "tests"


def create_app(db_path: str | Path | None = None) -> FastAPI:
    resolved = Path(db_path) if db_path else db.DEFAULT_DB_PATH

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.db_path = resolved
        conn = db.connect(resolved)
        try:
            db.init_db(conn)
        finally:
            conn.close()
        yield

    app = FastAPI(title="Cognitive Battery", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    app.mount("/tests", StaticFiles(directory=TESTS_DIR), name="tests")
    app.include_router(api.router)
    app.include_router(pages.router)
    return app


app = create_app()
