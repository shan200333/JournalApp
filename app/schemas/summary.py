from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel


class SummaryGenerateRequest(BaseModel):
    week_start: date
    week_end: date


class SummaryResponse(BaseModel):
    id: UUID
    user_id: UUID
    week_start: date
    week_end: date
    total_entries: int
    dominant_mood: Optional[str] = None
    most_used_tags: Optional[List[str]] = None
    created_at: datetime

    model_config = {"from_attributes": True}
