from pathlib import Path
from typing import Optional

import joblib
import numpy as np

_ML = Path(__file__).resolve().parents[2] / "ml"
_MODEL_PATH  = _ML / "models" / "model.pkl"
_SCALER_PATH = _ML / "models" / "scaler.pkl"

if not _MODEL_PATH.exists():
    _MODEL_PATH  = _ML / "model.pkl"
    _SCALER_PATH = _ML / "scaler.pkl"

if not _MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Model not found at {_MODEL_PATH}. "
        "Run: cd backend && python ml/preprocess_dataset.py && python ml/train_model.py"
    )

model  = joblib.load(_MODEL_PATH)
scaler = joblib.load(_SCALER_PATH)

FEATURES = [
    "attendance_percentage",
    "quiz_average",
    "assignment_average",
    "midterm_score",
    "participation_score",
    "study_hours_per_week",
    "previous_gpa",
]

# Class indices: 0 = low, 1 = medium, 2 = high
RISK_LABELS = {0: "low", 1: "medium", 2: "high"}


def _arr(ap: float, qa: float, aa: float, ms: float,
         ps: float, sh: float, gpa: float) -> np.ndarray:
    return np.array([[ap, qa, aa, ms, ps, sh, gpa]], dtype=float)


def predict_risk_label(
    attendance_percentage: float,
    quiz_average: float,
    assignment_average: float,
    midterm_score: float,
    participation_score: float,
    study_hours_per_week: float,
    previous_gpa: float,
) -> tuple[int, str, float]:
    """
    Returns (class_int, label, failure_probability).

    failure_probability = P(high risk) — always the probability of the worst
    outcome, regardless of which class was predicted. This prevents low-risk
    students from showing 90%+ failure probability.
    """
    data   = scaler.transform(_arr(
        attendance_percentage, quiz_average, assignment_average,
        midterm_score, participation_score, study_hours_per_week, previous_gpa,
    ))
    cls    = int(model.predict(data)[0])
    probas = model.predict_proba(data)[0]   # [p_low, p_medium, p_high]
    return cls, RISK_LABELS[cls], float(probas[2])


def predict_risk_proba(
    attendance_percentage: float,
    quiz_average: float,
    assignment_average: float,
    midterm_score: float,
    participation_score: float,
    study_hours_per_week: float,
    previous_gpa: float,
) -> dict:
    """Returns {"low": p, "medium": p, "high": p}."""
    data   = scaler.transform(_arr(
        attendance_percentage, quiz_average, assignment_average,
        midterm_score, participation_score, study_hours_per_week, previous_gpa,
    ))
    probas = model.predict_proba(data)[0]
    return {
        "low":    round(float(probas[0]), 4),
        "medium": round(float(probas[1]), 4),
        "high":   round(float(probas[2]), 4),
    }
