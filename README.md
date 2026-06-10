# FailSafe — Student Failure Risk Prediction System

FailSafe is an AI-powered early warning system designed to identify students at risk of academic failure before final semester results are released. The system uses machine learning to analyze attendance, academic performance, and behavioral indicators, providing transparent predictions through SHAP explainability and generating personalized intervention recommendations for faculty members.

---

## Problem Statement

In educational institutions, student failure often goes undetected until end-of-semester results, leaving little opportunity for meaningful intervention. Faculty members require a proactive, data-driven solution to identify at-risk students early and understand the factors contributing to their academic struggles.

FailSafe addresses this challenge by combining machine learning, explainable AI, and intervention planning into a single platform.

---

## Key Features

* Student Failure Risk Prediction using XGBoost
* Explainable AI using SHAP
* Personalized Intervention Recommendations
* CSV Upload for Bulk Student Processing
* Faculty Dashboard for Risk Monitoring
* Risk Distribution Analytics
* Student Performance Tracking
* Secure Authentication using JWT

---

## Tech Stack

### Frontend

* React.js
* Vite
* Tailwind CSS

### Backend

* FastAPI
* PostgreSQL
* SQLAlchemy
* JWT Authentication

### Machine Learning

* Python
* XGBoost
* Scikit-learn
* SHAP
* Pandas
* NumPy

### Visualization

* Matplotlib
* Recharts

---

## Project Structure

```text
failsafe/
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── database/
│   │   └── models/
│   ├── dataset/
│   ├── ml/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   └── services/
│   └── package.json
│
├── docs/
├── docker-compose.yml
└── README.md
```

---

## Dataset

This project uses the Student Performance Dataset from the UCI Machine Learning Repository (also available on Kaggle).

### Dataset Information

* Dataset: Student Performance Dataset
* Source: UCI Machine Learning Repository
* Records: 395 Students
* File Used: `student-mat.csv`

### Features Used

* Attendance Percentage
* Study Hours Per Week
* Previous GPA
* Quiz Average
* Assignment Average
* Midterm Score
* Participation Score

### Target Variable

`risk_level`

Risk Categories:

| Label | Risk Level  |
| ----- | ----------- |
| 0     | Low Risk    |
| 1     | Medium Risk |
| 2     | High Risk   |

---

## Machine Learning Model

### Algorithm

* XGBoost Classifier

### Model Performance

| Metric    | Score  |
| --------- | ------ |
| Accuracy  | 81.01% |
| Precision | 82.74% |
| Recall    | 81.01% |
| F1 Score  | 81.33% |
| ROC-AUC   | 95.53% |

### Explainability

SHAP (SHapley Additive exPlanations) is used to provide transparent predictions by identifying the factors contributing most to a student's predicted risk level.

---

## System Architecture

```text
React Frontend
       │
       ▼
FastAPI Backend
       │
       ▼
PostgreSQL Database
       │
       ▼
XGBoost Prediction Model
       │
       ▼
SHAP Explainability Engine
       │
       ▼
Intervention Recommendation System
```

---

## Installation and Setup

### Clone Repository

```bash
git clone https://github.com/shyamng-09/failsafe.git
cd failsafe
```

### Backend Setup

```bash
cd backend

pip install -r requirements.txt

python3 ml/preprocess_dataset.py

python3 ml/train_model.py

uvicorn app.main:app --reload
```

Backend runs at:

```text
http://localhost:8000
```

### Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

Frontend runs at:

```text
http://localhost:5173
```

---

## Docker Setup

```bash
docker compose up --build
```

---

## API Features

* User Authentication
* Student Management
* CSV Upload
* Risk Prediction
* SHAP Analysis
* Intervention Tracking
* Dashboard Analytics

