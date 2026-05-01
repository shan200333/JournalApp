from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.summary import WeeklySummary
from app.models.user import User
from app.schemas.summary import SummaryGenerateRequest, SummaryResponse
from app.services.summary_service import generate_weekly_summary

router = APIRouter(prefix="/summary", tags=["Summary"])


@router.post("/generate", response_model=SummaryResponse, status_code=201)
def generate_summary(
    payload: SummaryGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_weekly_summary(db, current_user.id, payload)


@router.get("/latest", response_model=SummaryResponse)
def get_latest_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    summary = (
        db.query(WeeklySummary)
        .filter(WeeklySummary.user_id == current_user.id)
        .order_by(WeeklySummary.created_at.desc())
        .first()
    )
    if not summary:
        raise HTTPException(status_code=404, detail="No summary found")
    return summary


@router.get("/history", response_model=List[SummaryResponse])
def get_summary_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(WeeklySummary)
        .filter(WeeklySummary.user_id == current_user.id)
        .order_by(WeeklySummary.created_at.desc())
        .all()
    )
