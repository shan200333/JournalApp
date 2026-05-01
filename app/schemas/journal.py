from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel


class TagInJournal(BaseModel):
    id: UUID
    name: str

    model_config = {"from_attributes": True}


class JournalCreate(BaseModel):
    title: Optional[str] = None
    content: str
    mood: Optional[str] = None
    is_favorite: bool = False
    tag_names: Optional[List[str]] = []


class JournalUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    mood: Optional[str] = None
    is_favorite: Optional[bool] = None
    tag_names: Optional[List[str]] = None


class JournalResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: Optional[str] = None
    content: str
    mood: Optional[str] = None
    is_favorite: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    tags: List[TagInJournal] = []

    model_config = {"from_attributes": True}
