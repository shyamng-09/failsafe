# FailSafe — Student Dropout Risk Prediction System

FailSafe uses machine learning to identify at-risk students early and recommend targeted interventions for educators and counselors.

---

## Project Structure

```
failsafe/
├── backend/          # FastAPI + ML services
│   ├── app/          # Routes, models, services, utils
│   ├── ml/           # Training script, dataset, saved model
│   └── .env          # Environment variables
├── frontend/         # React + Vite + Tailwind CSS
│   └── src/          # Pages, components, API service
├── docs/             # Architecture diagrams & presentation
└── docker-compose.yml
```

## Quick Start

### 1. Train the model
```bash
cd backend
pip install -r requirements.txt
python ml/train_model.py
```

### 2. Start the backend
```bash
uvicorn app.main:app --reload
```

### 3. Start the frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Or use Docker Compose
```bash
docker compose up --build
```

API will be available at `http://localhost:8000` and the UI at `http://localhost:5173`.

---

## Key Features

- **Risk Prediction** — GBM model trained on student academic and attendance data
- **SHAP Explainability** — Per-student feature importance charts
- **Intervention Tracking** — Log and resolve educator interventions
- **CSV Upload** — Bulk import student records

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `MONGO_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `DB_NAME` | `failsafe` | Database name |
| `SECRET_KEY` | `change-me-in-production` | JWT signing key |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime |

## Dataset

This project uses the Student Performance Dataset from UCI Machine Learning Repository (available on Kaggle).

Dataset File:
student-mat.csv

Number of Records:
395

Target Variable:
risk_level

Risk Categories:
- Low Risk
- Medium Risk
- High Risk

## Model

Algorithm Used:
- XGBoost Classifier

Evaluation Metrics:
- Accuracy
- Precision
- Recall
- F1 Score
- ROC-AUC

Explainability:
- SHAP
