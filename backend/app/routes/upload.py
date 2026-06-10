from io import StringIO
from datetime import datetime, timezone
from typing import Optional

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.student_db import StudentDB
from app.database.schema import RiskHistoryDB
from app.services.prediction_service import predict_risk_label

router = APIRouter(prefix="/students", tags=["students"])

REQUIRED_COLUMNS = {
    "attendance_percentage",
    "quiz_average",
    "assignment_average",
    "midterm_score",
    "participation_score",
    "study_hours_per_week",
    "previous_gpa",
}


@router.post("/upload")
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    contents = await file.read()
    try:
        df = pd.read_csv(StringIO(contents.decode("utf-8")))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {exc}")

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"CSV is missing required columns: {sorted(missing)}"
        )

    created = skipped = 0

    for i, row in df.iterrows():
        ap  = float(row["attendance_percentage"])
        qa  = float(row["quiz_average"])
        aa  = float(row["assignment_average"])
        ms  = float(row["midterm_score"])
        ps  = float(row["participation_score"])
        sh  = float(row["study_hours_per_week"])
        gpa = float(row["previous_gpa"])
        name = str(row["name"]).strip() if "name" in df.columns else f"Student {i + 1}"

        # Use CSV id column if present, otherwise auto-assign
        csv_id = None  # type: Optional[int]
        if "id" in df.columns and not pd.isna(row["id"]):
            try:
                csv_id = int(row["id"])
            except (ValueError, TypeError):
                csv_id = None

        # Skip duplicates — don't crash the whole upload
        if csv_id is not None:
            existing = db.query(StudentDB).filter(StudentDB.id == csv_id).first()
            if existing:
                skipped += 1
                continue

        _, label, score = predict_risk_label(ap, qa, aa, ms, ps, sh, gpa)

        kwargs = dict(
            name=name,
            attendance_percentage=ap,
            quiz_average=qa,
            assignment_average=aa,
            midterm_score=ms,
            participation_score=ps,
            study_hours_per_week=sh,
            previous_gpa=gpa,
            risk_score=score,
            risk_label=label,
        )
        if csv_id is not None:
            kwargs["id"] = csv_id

        student = StudentDB(**kwargs)
        db.add(student)
        db.flush()   # get student.id before adding history row

        db.add(RiskHistoryDB(
            student_id=student.id,
            risk_probability=score,
            risk_label=label,
            timestamp=datetime.now(timezone.utc),
        ))
        created += 1

    db.commit()

    msg = f"{created} student(s) imported successfully"
    if skipped:
        msg += f" ({skipped} skipped — ID already exists)"
    return {"message": msg, "rows": created, "skipped": skipped}
