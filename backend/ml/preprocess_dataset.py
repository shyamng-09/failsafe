"""
Preprocess the UCI Student Performance Dataset (student-mat.csv) into
the FAILSAFE feature schema.

Input:  backend/ml/dataset/student-mat.csv   (UCI format, semicolon-separated)
Output: backend/dataset/student.csv          (FAILSAFE format)

Feature mapping from UCI columns:
  absences      → attendance_percentage  (100 - absences*2, clipped 60-100)
  studytime     → study_hours_per_week   (studytime * 5, clipped 5-25)
  G1, G2        → previous_gpa           ((G1+G2)/40 * 4.0, 0-20 scale → 0-4.0)
  G1            → quiz_average           (G1/20 * 50 + 50 → mapped to 50-100)
  G2            → assignment_average     (G2/20 * 50 + 50 → mapped to 50-100)
  G1            → midterm_score          (G1/20 * 60 + 40 → mapped to 40-100)
  failures      → participation_score    (max(1, 10 - failures*2))
  G3            → grade                  (A/B/C/D/F from score thresholds)
  grade         → risk_level             (A/B=low, C=medium, D/F=high)

Run from backend/ directory:
    python ml/preprocess_dataset.py

If student-mat.csv is not present, a synthetic fallback dataset is generated.
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE        = Path(__file__).parent
# Primary location: backend/dataset/student-mat.csv
UCI_PATH    = BASE.parent / "dataset" / "student-mat.csv"
# Fallback: ml/dataset/student-mat.csv (legacy path)
if not UCI_PATH.exists():
    raise FileNotFoundError(
        "student-mat.csv not found. Please place Kaggle/UCI dataset in backend/dataset/"
    )

OUT_DIR     = BASE.parent / "dataset"
OUT_PATH    = OUT_DIR / "student.csv"
ALSO_SAVE   = BASE / "dataset" / "student.csv"   # keep ml/dataset copy in sync

OUT_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = [
    "attendance_percentage",
    "quiz_average",
    "assignment_average",
    "midterm_score",
    "participation_score",
    "study_hours_per_week",
    "previous_gpa",
]


def grade_from_g3(g3: float) -> str:
    """
    Map UCI G3 (0-20) to letter grade with balanced thresholds.
    Real Portuguese grading: pass is 10/20. We map to roughly:
      A: top ~25%  (G3 >= 15)
      B: next ~25% (G3 >= 12)
      C: middle    (G3 >= 9)
      D/F: bottom  (G3 < 9)
    This produces a more balanced distribution (~25/25/30/20 low/med/high).
    """
    if g3 >= 15: return "A"
    if g3 >= 12: return "B"
    if g3 >= 9:  return "C"
    if g3 >= 6:  return "D"
    return "F"


def risk_from_grade(grade: str) -> int:
    """
    A, B → Low risk   (performing well or adequately)
    C    → Medium risk (borderline, needs monitoring)
    D, F → High risk  (at risk of failure)
    """
    if grade in ("A", "B"): return 0
    if grade == "C":        return 1
    return 2  # D or F


def load_uci(path: Path) -> pd.DataFrame:
    """Load and map UCI student-mat.csv to FAILSAFE features."""
    df = pd.read_csv(path, sep=";")

    out = pd.DataFrame()
    out["attendance_percentage"] = np.clip(100 - df["absences"] * 2, 60, 100).round(1)
    out["study_hours_per_week"]  = np.clip(df["studytime"] * 5, 5, 25).astype(float)
    out["previous_gpa"]          = np.clip(
        ((df["G1"] + df["G2"]) / 40.0 * 4.0), 1.0, 4.0
    ).round(2)
    # Map 0-20 grades to 50-100 scale
    out["quiz_average"]       = np.clip(df["G1"] / 20 * 50 + 50, 50, 100).round(1)
    out["assignment_average"] = np.clip(df["G2"] / 20 * 50 + 50, 50, 100).round(1)
    out["midterm_score"]      = np.clip(df["G1"] / 20 * 60 + 40, 40, 100).round(1)
    out["participation_score"] = np.clip(10 - df["failures"] * 2, 1, 10).astype(int)

    out["grade"]      = df["G3"].apply(grade_from_g3)
    out["risk_level"] = out["grade"].apply(risk_from_grade)

    return out


def main():
    print("── FAILSAFE Dataset Preprocessor ────────────────────")

    if UCI_PATH.exists():
        print(f"  Loading UCI dataset from {UCI_PATH}")
        df = load_uci(UCI_PATH)
        source = "UCI student-mat.csv"
    else:
        df = generate_synthetic()
        source = "synthetic fallback"

    # Distribution report
    labels = {0: "low", 1: "medium", 2: "high"}
    print(f"\n  Source     : {source}")
    print(f"  Total rows : {len(df)}")
    print("  Risk distribution:")
    for k, label in labels.items():
        n = (df["risk_level"] == k).sum()
        print(f"    {label:8s} ({k}): {n:4d}  ({n/len(df)*100:.1f}%)")

    # Save to both locations
    df.to_csv(OUT_PATH,  index=False)
    df.to_csv(ALSO_SAVE, index=False)
    print(f"\n  Saved → {OUT_PATH}")
    print(f"  Saved → {ALSO_SAVE}")


if __name__ == "__main__":
    main()
