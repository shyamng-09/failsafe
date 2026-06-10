from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.database.schema import RiskHistoryDB
from app.models.risk_history_model import RiskHistoryResponse
from app.models.student_db import StudentDB

router = APIRouter(prefix="/risk-history", tags=["risk-history"])


@router.get("/{student_id}", response_model=List[RiskHistoryResponse])
def get_risk_history(student_id: int, db: Session = Depends(get_db)):
    # Return 404 if student doesn't exist
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return (
        db.query(RiskHistoryDB)
        .filter(RiskHistoryDB.student_id == student_id)
        .order_by(RiskHistoryDB.timestamp.asc())
        .all()
    )
