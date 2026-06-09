from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class InterventionResponse(BaseModel):
    id: int
    student_id: int
    text: str
    priority: str
    status: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class InterventionUpdate(BaseModel):
    status: str  # open / in_progress / completed
