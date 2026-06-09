from typing import List, Dict


def generate_interventions(
    attendance_percentage,
    quiz_average,
    assignment_average,
    midterm_score,
    participation_score,
    study_hours_per_week,
    previous_gpa,
) -> List[Dict]:
    recs = []

    if attendance_percentage < 70:
        recs.append({"text": "Attendance is critically low — mandatory attendance tracking required", "priority": "high"})
    elif attendance_percentage < 80:
        recs.append({"text": "Attendance below 80% — meet with faculty mentor weekly", "priority": "medium"})

    if quiz_average < 55:
        recs.append({"text": "Quiz scores critically low — attend weekly revision sessions", "priority": "high"})
    elif quiz_average < 65:
        recs.append({"text": "Quiz average below threshold — review material after each class", "priority": "medium"})

    if assignment_average < 60:
        recs.append({"text": "Assignment scores need urgent improvement — seek instructor feedback", "priority": "high"})
    elif assignment_average < 70:
        recs.append({"text": "Assignment average is borderline — submit all work on time", "priority": "medium"})

    if midterm_score < 50:
        recs.append({"text": "Midterm score is critical — intensive tutoring before finals required", "priority": "high"})
    elif midterm_score < 65:
        recs.append({"text": "Midterm below average — focus revision on weak topics", "priority": "medium"})

    if participation_score <= 3:
        recs.append({"text": "Very low class participation — engage actively in discussions", "priority": "medium"})

    if study_hours_per_week < 8:
        recs.append({"text": "Study time insufficient — follow structured study plan (10+ hrs/week)", "priority": "medium"})

    if previous_gpa < 2.0:
        recs.append({"text": "Previous GPA critically low — academic counselling strongly recommended", "priority": "high"})
    elif previous_gpa < 2.5:
        recs.append({"text": "GPA trend is concerning — create an academic improvement plan", "priority": "medium"})

    if not recs:
        recs.append({"text": "Student is performing well — maintain current academic habits", "priority": "low"})

    return recs
