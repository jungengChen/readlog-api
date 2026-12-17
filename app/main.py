from fastapi import FastAPI

from .database import Base, engine
from .routers import books, stats

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ReadLog API", version="1.0.0")
app.include_router(books.router)
app.include_router(stats.router)
