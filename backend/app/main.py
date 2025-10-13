from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import auth, expenses, linepay, ocr
from .config import get_settings
from .database import Base, engine
from .line_webhook import router as line_router


logging.basicConfig(level=logging.INFO)

settings = get_settings()

app = FastAPI(title="LOA Budget Backend")

origins = settings.cors_origins()
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, bool]:
    return {"ok": True}


app.include_router(auth.router, prefix="/api")
app.include_router(ocr.router, prefix="/api")
app.include_router(expenses.router, prefix="/api")
app.include_router(linepay.router, prefix="/api")
app.include_router(line_router)

