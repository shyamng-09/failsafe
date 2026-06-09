from pathlib import Path

import joblib
import numpy as np
import shap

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

model     = joblib.load(_MODEL_PATH)
scaler    = joblib.load(_SCALER_PATH)
explainer = shap.TreeExplainer(model)

FEATURE_NAMES = [
    "attendance_percentage",
    "quiz_average",
    "assignment_average",
    "midterm_score",
    "participation_score",
    "study_hours_per_week",
    "previous_gpa",
]


def _raw(ap: float, qa: float, aa: float, ms: float,
         ps: float, sh: float, gpa: float) -> np.ndarray:
    return np.array([[ap, qa, aa, ms, ps, sh, gpa]], dtype=float)


def _extract_vals(shap_values, cls: int) -> np.ndarray:
    """Handle list-of-arrays or 3-D ndarray SHAP output formats."""
    if isinstance(shap_values, list):
        return np.array(shap_values[cls])[0]
    if isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
        return shap_values[0, :, cls]
    return shap_values[0]


def explain_prediction(
    attendance_percentage: float,
    quiz_average: float,
    assignment_average: float,
    midterm_score: float,
    participation_score: float,
    study_hours_per_week: float,
    previous_gpa: float,
) -> dict:
    """
    Returns {feature_name: shap_value} for the predicted risk class.
    Positive = pushes toward that class; negative = pushes away.
    """
    data_scaled = scaler.transform(
        _raw(attendance_percentage, quiz_average, assignment_average,
             midterm_score, participation_score, study_hours_per_week, previous_gpa)
    )
    cls         = int(model.predict(data_scaled)[0])
    shap_values = explainer.shap_values(data_scaled)
    vals        = _extract_vals(shap_values, cls)
    return {name: float(vals[i]) for i, name in enumerate(FEATURE_NAMES)}
