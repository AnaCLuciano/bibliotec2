from fastapi import FastAPI

from . import models  # noqa: F401  (registra las tablas)
from .database import Base, engine
from .routers import books, loans, members

Base.metadata.create_all(bind=engine)

app = FastAPI(title="BiblioTec", description="Gestión de préstamos de una biblioteca universitaria", version="1.0.0")
app.include_router(books)
app.include_router(members)
app.include_router(loans)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
