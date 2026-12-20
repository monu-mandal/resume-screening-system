"""Stateless HTTP interface. The optional Vite build is served on the same origin."""
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from .scoring import analyze

app = FastAPI(title="FolioMatch API", version="2.1.0")


class Documents(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    resume: str = Field(min_length=1, max_length=60000)
    job: str = Field(min_length=1, max_length=20000)


class Report(BaseModel):
    score: float
    coverage: float
    similarity: float
    matched: list[str]
    missing: list[str]
    fallback: bool
    role: str
    overlap: float


@app.middleware("http")
async def request_limits(request: Request, call_next):
    if request.method == "POST" and request.url.path.startswith("/api/"):
        length = request.headers.get("content-length", "")
        if not length.isascii() or not length.isdigit() or len(length) > 10:
            return JSONResponse({"detail": "Content-Length required"}, status_code=411)
        if int(length) > 512000:
            return JSONResponse({"detail": "Request too large"}, status_code=413)
        if request.headers.get("content-type", "").split(";")[0].strip() != "application/json":
            return JSONResponse({"detail": "JSON required"}, status_code=415)
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_input(request: Request, error: RequestValidationError):
    # FastAPI's default handler can echo the submitted documents.
    return JSONResponse({"detail": "Check the resume and job text and their lengths."},
                        status_code=422)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/analyze", response_model=Report)
def score(documents: Documents):
    try:
        return analyze(documents.resume, documents.job)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


if os.getenv("SERVE_FRONTEND") == "1":
    dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
    app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
