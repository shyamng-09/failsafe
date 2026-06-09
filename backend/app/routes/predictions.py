from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.student_db import StudentDB
from app.services.prediction_service import predict_risk_label, predict_risk_proba

router = APIRouter(prefix="/predictions", tags=["predictions"])


def _features(s: StudentDB):
    return (
        s.attendance_percentage,
        s.quiz_average,
        s.assignment_average,
        s.midterm_score,
        s.participation_score,
        s.study_hours_per_week,
        s.previous_gpa,
    )


@router.get("/{student_id}")
def get_prediction(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    _, label, score = predict_risk_label(*_features(student))
    probas = predict_risk_proba(*_features(student))
    return {
        "risk_score":    round(score, 4),
        "risk_label":    label,
        "probabilities": probas,
    }
