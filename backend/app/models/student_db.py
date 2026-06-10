from sqlalchemy import Column, Float, Integer, String

from app.database.schema import Base


class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String)

    # New feature set
    attendance_percentage = Column(Float)   # 60-100
    quiz_average          = Column(Float)   # 50-100
    assignment_average    = Column(Float)   # 50-100
    midterm_score         = Column(Float)   # 40-100
    participation_score   = Column(Float)   # 1-10
    study_hours_per_week  = Column(Float)   # 5-25
    previous_gpa          = Column(Float)   # 1.0-4.0

    # Derived / predicted fields
    risk_score = Column(Float,  nullable=True)  # probability 0.0-1.0
    risk_label = Column(String, nullable=True)  # "low", "medium", "high"
