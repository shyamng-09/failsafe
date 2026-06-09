from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.dependencies import get_db
from app.database.schema import ModelMetricsDB

router = APIRouter(prefix="/model", tags=["model"])


@router.get("/metrics")
def get_metrics(db: Session = Depends(get_db)):
    latest = db.query(ModelMetricsDB).order_by(ModelMetricsDB.trained_at.desc()).first()
    if not latest:
        return {
            "accuracy": None, "precision": None,
            "recall": None, "f1_score": None, "roc_auc": None,
            "trained_at": None, "message": "No metrics stored yet. Run training first."
        }
    return {
        "accuracy":   round(latest.accuracy, 4) if latest.accuracy else None,
        "precision":  round(latest.precision, 4) if latest.precision else None,
        "recall":     round(latest.recall, 4) if latest.recall else None,
        "f1_score":   round(latest.f1_score, 4) if latest.f1_score else None,
        "roc_auc":    round(latest.roc_auc, 4) if latest.roc_auc else None,
        "trained_at": latest.trained_at.isoformat() if latest.trained_at else None,
    }
