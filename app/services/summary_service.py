from collections import Counter
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.journal import JournalEntry
from app.models.summary import WeeklySummary
from app.schemas.summary import SummaryGenerateRequest


def generate_weekly_summary(db: Session, user_id: UUID, request: SummaryGenerateRequest) -> WeeklySummary:
    entries = (
        db.query(JournalEntry)
        .filter(
            JournalEntry.user_id == user_id,
            JournalEntry.created_at >= request.week_start,
            JournalEntry.created_at <= request.week_end,
        )
        .all()
    )

    total_entries = len(entries)

    moods = [e.mood for e in entries if e.mood]
    dominant_mood = Counter(moods).most_common(1)[0][0] if moods else None

    tag_names: list[str] = []
    for entry in entries:
        for tag in entry.tags:
            tag_names.append(tag.name)
    most_used_tags = [name for name, _ in Counter(tag_names).most_common(3)]

    summary = WeeklySummary(
        user_id=user_id,
        week_start=request.week_start,
        week_end=request.week_end,
        total_entries=total_entries,
        dominant_mood=dominant_mood,
        most_used_tags=most_used_tags if most_used_tags else [],
    )
    db.add(summary)
    db.commit()
    db.refresh(summary)
    return summary
