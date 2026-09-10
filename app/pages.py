"""HTML pages (Jinja2): dashboard and per-test history."""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates

from . import db as db_mod
from .registry import TEST_REGISTRY, is_known_test

router = APIRouter()

templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parent.parent / "templates")
)


@router.get("/")
def index(request: Request, db=Depends(db_mod.get_db)):
    recent = db_mod.get_results(db, limit=6)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"test_registry": TEST_REGISTRY, "recent": recent},
    )


@router.get("/history/{test}")
def history(test: str, request: Request, db=Depends(db_mod.get_db)):
    if not is_known_test(test):
        raise HTTPException(status_code=404, detail=f"Unknown test: {test!r}")
    info = TEST_REGISTRY[test]
    results = db_mod.get_results(db, test=test, limit=100)
    scores = [r["score"] for r in results]
    best = (
        (min(scores) if scores else None)
        if info["lower_is_better"]
        else (max(scores) if scores else None)
    )
    stats = {
        "count": len(results),
        "best": best,
        "latest": results[0]["score"] if results else None,
    }
    return templates.TemplateResponse(
        request=request,
        name="history.html",
        context={"test": test, "info": info, "results": results, "stats": stats},
    )
