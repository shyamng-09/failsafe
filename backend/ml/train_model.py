"""
FAILSAFE — XGBoost Training Pipeline
====================================

Dataset:
    UCI Student Performance Dataset (student-mat.csv)

Risk Labels:
    0 = Low Risk
    1 = Medium Risk
    2 = High Risk

Evaluation Metrics:
    - Accuracy
    - Precision
    - Recall
    - F1 Score
    - ROC-AUC

Run from backend/ directory:

    python3 ml/preprocess_dataset.py
    python3 ml/train_model.py
"""

from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

# ──────────────────────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────────────────────

BASE = Path(__file__).parent

DATA_PATH = BASE.parent / "dataset" / "student.csv"
FALLBACK = BASE / "dataset" / "student.csv"

MODELS_DIR = BASE / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODELS_DIR / "model.pkl"
SCALER_PATH = MODELS_DIR / "scaler.pkl"

# ──────────────────────────────────────────────────────────────
# Features
# ──────────────────────────────────────────────────────────────

FEATURES = [
    "attendance_percentage",
    "quiz_average",
    "assignment_average",
    "midterm_score",
    "participation_score",
    "study_hours_per_week",
    "previous_gpa",
]
# ── Load ──────────────────────────────────────────────────────────────────────
def _assign_risk(row) -> int:
    if "risk_level" in row and not pd.isna(row.get("risk_level")):
        return int(row["risk_level"])
    grade = str(row.get("grade", "")).strip().upper()
    if grade in ("A", "B"): return 0
    if grade == "C":        return 1
    return 2

path = DATA_PATH if DATA_PATH.exists() else FALLBACK
print(f"── Loading dataset from {path}")
df = pd.read_csv(path)
df["risk_level"] = df.apply(_assign_risk, axis=1)

print(f"   Real rows  : {len(df)}")
labels_map = {0: "low", 1: "medium", 2: "high"}
for k, label in labels_map.items():
    n = (df["risk_level"] == k).sum()
    print(f"   {label:8s}: {n:4d}  ({n/len(df)*100:.1f}%)")

# ── Augment ───────────────────────────────────────────────────────────────────
X_all = df[FEATURES].values.astype(float)
y_all = df["risk_level"].values

print(f"\n── Using real dataset only : {len(X_all)} rows")

# ── Split ─────────────────────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X_all, y_all, test_size=0.2, random_state=42, stratify=y_all
)

scaler  = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test  = scaler.transform(X_test)

# ── Train ─────────────────────────────────────────────────────────────────────
model = XGBClassifier(
    n_estimators=100,
    max_depth=3,
    learning_rate=0.1,
    num_class=3,
    objective="multi:softprob",
    random_state=42,
    eval_metric="mlogloss",
)
model.fit(X_train, y_train)

# ── Evaluate ──────────────────────────────────────────────────────────────────
y_pred  = model.predict(X_test)
y_proba = model.predict_proba(X_test)

accuracy  = float(accuracy_score(y_test, y_pred))
precision = float(precision_score(y_test, y_pred, average="weighted", zero_division=0))
recall    = float(recall_score(y_test, y_pred, average="weighted", zero_division=0))
f1        = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))
try:
    roc_auc = float(roc_auc_score(y_test, y_proba, multi_class="ovr", average="weighted"))
except Exception:
    roc_auc = None

print("\n── Evaluation ──────────────────────────────────────")
print(f"   Accuracy  : {accuracy:.4f}  ({accuracy*100:.2f}%)")
print(f"   Precision : {precision:.4f}")
print(f"   Recall    : {recall:.4f}")
print(f"   F1 Score  : {f1:.4f}")
if roc_auc:
    print(f"   ROC-AUC   : {roc_auc:.4f}")
print()
print(classification_report(y_test, y_pred, target_names=["low", "medium", "high"]))

# ── Save models ───────────────────────────────────────────────────────────────
joblib.dump(model,  MODEL_PATH)
joblib.dump(scaler, SCALER_PATH)
joblib.dump(model,  BASE / "model.pkl")
joblib.dump(scaler, BASE / "scaler.pkl")
print(f"── Saved → {MODEL_PATH}")

# ── Save metrics to DB ────────────────────────────────────────────────────────
try:
    import sys
    sys.path.insert(0, str(BASE.parent))
    from app.database.connection import SessionLocal
    from app.database.schema import ModelMetricsDB

    db = SessionLocal()
    db.add(ModelMetricsDB(
        accuracy=round(accuracy, 4),
        precision=round(precision, 4),
        recall=round(recall, 4),
        f1_score=round(f1, 4),
        roc_auc=round(roc_auc, 4) if roc_auc else None,
    ))
    db.commit()
    db.close()
    print("── Metrics saved to database ✓")
except Exception as e:
    print(f"── Could not save metrics to database: {e}")
