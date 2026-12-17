from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=schemas.StatsOut)
def get_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(models.Book.id)).scalar()
    rows = (
        db.query(models.Book.status, func.count(models.Book.id))
        .group_by(models.Book.status)
        .all()
    )
    by_status = {status: 0 for status in schemas.VALID_STATUSES}
    for status, count in rows:
        by_status[status] = count

    rated_count, average = db.query(
        func.count(models.Book.rating), func.avg(models.Book.rating)
    ).one()

    return schemas.StatsOut(
        total=total,
        by_status=by_status,
        average_rating=round(average, 2) if average is not None else None,
        rated_count=rated_count,
    )
