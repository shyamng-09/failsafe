from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from datetime import datetime, timezone


class Base(DeclarativeBase):
    pass


class InterventionDB(Base):
    __tablename__ = "interventions"
    id          = Column(Integer, primary_key=True, index=True)
    student_id  = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    text        = Column(String, nullable=False)
    priority    = Column(String, default="medium")   # high / medium / low
    status      = Column(String, default="open")     # open / in_progress / completed
    created_at  = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at  = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class RiskHistoryDB(Base):
    __tablename__ = "student_risk_history"
    id               = Column(Integer, primary_key=True, index=True)
    student_id       = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    risk_probability = Column(Float, nullable=False)
    risk_label       = Column(String, nullable=False)
    timestamp        = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ModelMetricsDB(Base):
    __tablename__ = "model_metrics"
    id        = Column(Integer, primary_key=True, index=True)
    accuracy  = Column(Float)
    precision = Column(Float)
    recall    = Column(Float)
    f1_score  = Column(Float)
    roc_auc   = Column(Float, nullable=True)
    trained_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
