from fastapi import FastAPI

from app.db.session import Base, engine
from app.routes import books

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Book Library API")

app.include_router(books.router)


@app.get("/health")
def health():
    return {"status": "ok"}
