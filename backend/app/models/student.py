from typing import Optional
from pydantic import BaseModel, Field


class Student(BaseModel):
    name:                 str
    attendance_percentage: float = Field(..., ge=60,  le=100, description="Attendance percentage 60-100")
    quiz_average:          float = Field(..., ge=50,  le=100, description="Quiz average 50-100")
    assignment_average:    float = Field(..., ge=50,  le=100, description="Assignment average 50-100")
    midterm_score:         float = Field(..., ge=40,  le=100, description="Midterm score 40-100")
    participation_score:   float = Field(..., ge=1,   le=10,  description="Participation score 1-10")
    study_hours_per_week:  float = Field(..., ge=5,   le=25,  description="Study hours per week 5-25")
    previous_gpa:          float = Field(..., ge=1.0, le=4.0, description="Previous GPA 1.0-4.0")


class StudentResponse(BaseModel):
    id:                    int
    name:                  str
    attendance_percentage: float
    quiz_average:          float
    assignment_average:    float
    midterm_score:         float
    participation_score:   float
    study_hours_per_week:  float
    previous_gpa:          float
    risk_score:            Optional[float] = None
    risk_label:            Optional[str]   = None

    class Config:
        from_attributes = True
