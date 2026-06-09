from pydantic import BaseModel
from datetime import datetime


class RiskHistoryResponse(BaseModel):
    id: int
    student_id: int
    risk_probability: float
    risk_label: str
    timestamp: datetime

    class Config:
        from_attributes = True
