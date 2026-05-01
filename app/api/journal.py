from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.journal import JournalEntry
from app.models.tag import Tag
from app.models.user import User
from app.schemas.journal import JournalCreate, JournalResponse, JournalUpdate

router = APIRouter(prefix="/journal", tags=["Journal"])


def get_or_create_tags(db: Session, names: List[str]) -> List[Tag]:
    tags = []
    for raw in names:
        name = raw.strip().lower()
        if not name:
            continue
        tag = db.query(Tag).filter(Tag.name == name).first()
        if not tag:
            tag = Tag(name=name)
            db.add(tag)
            db.flush()
        tags.append(tag)
    return tags


@router.post("/", response_model=JournalResponse, status_code=201)
def create_entry(
    payload: JournalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = JournalEntry(
        user_id=current_user.id,
        title=payload.title,
        content=payload.content,
        mood=payload.mood,
        is_favorite=payload.is_favorite,
    )
    if payload.tag_names:
        entry.tags = get_or_create_tags(db, payload.tag_names)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/", response_model=List[JournalResponse])
def list_entries(
    mood: Optional[str] = Query(None, description="Filter by mood"),
    tag: Optional[str] = Query(None, description="Filter by tag name"),
    from_date: Optional[datetime] = Query(None, description="Start of date range (ISO 8601)"),
    to_date: Optional[datetime] = Query(None, description="End of date range (ISO 8601)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(JournalEntry).filter(JournalEntry.user_id == current_user.id)
    if mood:
        query = query.filter(JournalEntry.mood == mood)
    if from_date:
        query = query.filter(JournalEntry.created_at >= from_date)
    if to_date:
        query = query.filter(JournalEntry.created_at <= to_date)
    if tag:
        query = query.join(JournalEntry.tags).filter(Tag.name == tag)
    return query.order_by(JournalEntry.created_at.desc()).all()


@router.get("/{entry_id}", response_model=JournalResponse)
def get_entry(
    entry_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    if entry.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return entry


@router.put("/{entry_id}", response_model=JournalResponse)
def update_entry(
    entry_id: UUID,
    payload: JournalUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    if entry.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    if payload.title is not None:
        entry.title = payload.title
    if payload.content is not None:
        entry.content = payload.content
    if payload.mood is not None:
        entry.mood = payload.mood
    if payload.is_favorite is not None:
        entry.is_favorite = payload.is_favorite
    if payload.tag_names is not None:
        entry.tags = get_or_create_tags(db, payload.tag_names)

    entry.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}")
def delete_entry(
    entry_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    if entry.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    db.delete(entry)
    db.commit()
    return {"message": "Entry deleted"}
