from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.student import Student, StudentResponse
from app.models.student_db import StudentDB
from app.database.schema import RiskHistoryDB
from app.services.prediction_service import predict_risk_label

router = APIRouter(prefix="/students", tags=["students"])


def _attach_risk(student_db: StudentDB, db: Session = None) -> StudentDB:
    _, label, score = predict_risk_label(
        student_db.attendance_percentage, student_db.quiz_average,
        student_db.assignment_average, student_db.midterm_score,
        student_db.participation_score, student_db.study_hours_per_week,
        student_db.previous_gpa,
    )
    student_db.risk_score = score
    student_db.risk_label = label
    if db and student_db.id:
        snapshot = RiskHistoryDB(
            student_id=student_db.id,
            risk_probability=score,
            risk_label=label,
            timestamp=datetime.now(timezone.utc),
        )
        db.add(snapshot)
    return student_db


@router.get("/", response_model=List[StudentResponse])
def get_students(db: Session = Depends(get_db)):
    return db.query(StudentDB).order_by(StudentDB.risk_score.desc().nullslast()).all()


@router.post("/", response_model=StudentResponse, status_code=201)
def create_student(student: Student, db: Session = Depends(get_db)):
    new_student = StudentDB(
        name=student.name,
        attendance_percentage=student.attendance_percentage,
        quiz_average=student.quiz_average,
        assignment_average=student.assignment_average,
        midterm_score=student.midterm_score,
        participation_score=student.participation_score,
        study_hours_per_week=student.study_hours_per_week,
        previous_gpa=student.previous_gpa,
    )
    _attach_risk(new_student)
    db.add(new_student)
    db.flush()
    _attach_risk(new_student, db)
    db.commit()
    db.refresh(new_student)
    return new_student


@router.delete("/", status_code=200)
def delete_all_students(db: Session = Depends(get_db)):
    count = db.query(StudentDB).delete()
    db.commit()
    return {"message": f"Deleted {count} student(s)", "count": count}


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.delete("/{student_id}", status_code=200)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    db.delete(student)
    db.commit()
    return {"message": "Student deleted"}
