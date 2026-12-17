from sqlalchemy import Column, DateTime, Float, Integer, String, func

from .database import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    author = Column(String(100), nullable=False)
    status = Column(String(20), nullable=False, default="want")
    rating = Column(Float, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
