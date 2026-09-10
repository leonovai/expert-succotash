"""REST API: reading and writing results."""
from __future__ import annotations

import math

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from . import db as db_mod
from .registry import is_known_test

router = APIRouter(prefix="/api", tags=["api"])


class ResultIn(BaseModel):
    test: str
    score: float
    details: dict = Field(default_factory=dict)


@router.post("/results", status_code=201)
def create_result(body: ResultIn, db=Depends(db_mod.get_db)):
    if not is_known_test(body.test):
        raise HTTPException(status_code=422, detail=f"Unknown test: {body.test!r}")
    if not math.isfinite(body.score):
        raise HTTPException(status_code=422, detail="score must be a finite number")
    row_id = db_mod.save_result(db, body.test, body.score, body.details)
    row = db.execute("SELECT created_at FROM results WHERE id = ?", (row_id,)).fetchone()
    return {"id": row_id, "created_at": row["created_at"]}


@router.get("/results")
def list_results(
    test: str | None = Query(default=None),
    db=Depends(db_mod.get_db),
):
    if test is not None and not is_known_test(test):
        raise HTTPException(status_code=422, detail=f"Unknown test: {test!r}")
    return {"results": db_mod.get_results(db, test=test)}
