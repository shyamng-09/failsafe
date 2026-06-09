from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.dependencies import get_db
from app.models.student_db import StudentDB
from app.services.shap_service import explain_prediction

router = APIRouter(prefix="/explanations", tags=["explanations"])

FEATURE_LABELS = {
    "attendance_percentage": "Attendance Rate",
    "quiz_average":          "Quiz Average",
    "assignment_average":    "Assignment Average",
    "midterm_score":         "Midterm Score",
    "participation_score":   "Class Participation",
    "study_hours_per_week":  "Weekly Study Hours",
    "previous_gpa":          "Previous GPA",
}

FEATURE_EXPLANATIONS = {
    "attendance_percentage": "Percentage of classes attended",
    "quiz_average":          "Average score across all quizzes",
    "assignment_average":    "Average assignment submission score",
    "midterm_score":         "Midterm examination score",
    "participation_score":   "Class participation and engagement rating",
    "study_hours_per_week":  "Self-reported weekly study hours",
    "previous_gpa":          "GPA from previous semester",
}


@router.get("/{student_id}")
def explain(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    shap_vals = explain_prediction(
        student.attendance_percentage, student.quiz_average,
        student.assignment_average, student.midterm_score,
        student.participation_score, student.study_hours_per_week,
        student.previous_gpa,
    )

    # Sort by absolute SHAP value descending
    sorted_factors = sorted(shap_vals.items(), key=lambda x: abs(x[1]), reverse=True)

    factors = []
    for feature, shap_value in sorted_factors:
        factors.append({
            "feature":     feature,
            "label":       FEATURE_LABELS.get(feature, feature),
            "shap_value":  round(shap_value, 4),
            "impact":      "increases_risk" if shap_value > 0 else "decreases_risk",
            "explanation": FEATURE_EXPLANATIONS.get(feature, ""),
        })

    return {
        "student_id":  student_id,
        "risk_label":  student.risk_label,
        "top_factors": factors[:5],
        "all_factors": factors,
        "features":    [f["feature"] for f in factors],
        "shap_values": [f["shap_value"] for f in factors],
    }
