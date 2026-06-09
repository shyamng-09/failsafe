from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.dependencies import get_db
from app.database.schema import InterventionDB
from app.models.student_db import StudentDB
from app.models.intervention_model import InterventionResponse, InterventionUpdate
from app.services.intervention_service import generate_interventions
from typing import List

router = APIRouter(prefix="/interventions", tags=["interventions"])


@router.get("/{student_id}", response_model=List[InterventionResponse])
def get_interventions(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    existing = db.query(InterventionDB).filter(InterventionDB.student_id == student_id).all()
    if existing:
        return existing

    # Generate and persist
    recs = generate_interventions(
        student.attendance_percentage, student.quiz_average,
        student.assignment_average, student.midterm_score,
        student.participation_score, student.study_hours_per_week,
        student.previous_gpa,
    )
    created = []
    for rec in recs:
        iv = InterventionDB(
            student_id=student_id,
            text=rec["text"],
            priority=rec["priority"],
            status="open",
        )
        db.add(iv)
        created.append(iv)
    db.commit()
    for iv in created:
        db.refresh(iv)
    return created


@router.patch("/{intervention_id}", response_model=InterventionResponse)
def update_intervention(intervention_id: int, body: InterventionUpdate, db: Session = Depends(get_db)):
    iv = db.query(InterventionDB).filter(InterventionDB.id == intervention_id).first()
    if not iv:
        raise HTTPException(status_code=404, detail="Intervention not found")
    valid = {"open", "in_progress", "completed"}
    if body.status not in valid:
        raise HTTPException(status_code=422, detail=f"Status must be one of {valid}")
    iv.status = body.status
    db.commit()
    db.refresh(iv)
    return iv
