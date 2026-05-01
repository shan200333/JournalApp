from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.journal import JournalEntry
from app.models.user import User

router = APIRouter(prefix="/insights", tags=["Insights"])


@router.get("/mood-distribution")
def mood_distribution(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    results = (
        db.query(JournalEntry.mood, func.count(JournalEntry.id))
        .filter(JournalEntry.user_id == current_user.id, JournalEntry.mood.isnot(None))
        .group_by(JournalEntry.mood)
        .all()
    )
    return {"mood_distribution": {mood: count for mood, count in results}}


@router.get("/top-tags")
def top_tags(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entries = db.query(JournalEntry).filter(JournalEntry.user_id == current_user.id).all()
    tag_counter: Counter = Counter()
    for entry in entries:
        for tag in entry.tags:
            tag_counter[tag.name] += 1
    return {
        "top_tags": [
            {"tag": name, "count": count} for name, count in tag_counter.most_common(10)
        ]
    }


@router.get("/entries-per-day")
def entries_per_day(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    results = (
        db.query(
            func.date(JournalEntry.created_at).label("day"),
            func.count(JournalEntry.id).label("count"),
        )
        .filter(JournalEntry.user_id == current_user.id)
        .group_by("day")
        .order_by("day")
        .all()
    )
    return {
        "entries_per_day": [{"date": str(day), "count": count} for day, count in results]
    }
